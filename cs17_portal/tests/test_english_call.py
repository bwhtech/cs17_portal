# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

import re
from unittest.mock import patch

import frappe
import requests
from frappe.tests import IntegrationTestCase
from frappe.utils import add_to_date, now_datetime

from cs17_portal import english_call, english_homework, english_review
from cs17_portal.elevenlabs import ElevenLabs
from cs17_portal.english_listening import compare
from cs17_portal.english_stories import CALL, SCENARIO, get_todays_scenario, narrate, narrate_stories
from cs17_portal.english_tutor import FIRST_MESSAGE, PROMPT, main_part
from cs17_portal.tests.test_ai_grading import ai_reply
from cs17_portal.tests.test_api import make_cohort, make_profile, make_user

CONVERSATION = {
	"status": "done",
	"has_audio": True,
	"metadata": {"call_duration_secs": 95},
	"transcript": [
		{"role": "agent", "message": "What did Ravi lose?", "time_in_call_secs": 1},
		{"role": "user", "message": "He lose his charger.", "time_in_call_secs": 6},
		{"role": "agent", "message": None, "time_in_call_secs": 9},
	],
}
REVIEW = {
	"praise": "You answered fast.",
	"corrections": [
		{
			"said": "He lose his charger.",
			"better": "He lost his charger.",
			"why": "It is in the past.",
			"meaning": "उसका चार्जर खो गया।",
			"pieces": [{"text": "He lost", "meaning": "उसने खो दिया"}, {"text": "no meaning"}],
		},
		{"said": "no better form given"},
	],
	"words": [
		{
			"word": "run out",
			"meaning": "खत्म होना",
			"example": "My battery ran out.",
			"example_meaning": "मेरी बैटरी खत्म हो गई।",
		}
	],
	"writing_task": "Write about a day when something ran out.",
	"remember": "Practise the past tense.",
	"suggested_level": "C2",
	"concern": "",
}
RECORDING = "data:audio/webm;codecs=opus;base64,GkXfow=="


class TestEnglishCall(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cohort = make_cohort("C910TEST")
		cls.student_user = make_user("student910@cs17test.com")
		cls.student = make_profile("Student", cohort, cls.student_user, "Aarav Sharma")
		cls.other_user = make_user("other910@cs17test.com")
		make_profile("Student", cohort, cls.other_user, "Diya Nair")
		cls.faculty_user = make_user("faculty910@cs17test.com")
		make_profile("Faculty", cohort, cls.faculty_user, "Meera Iyer")
		cls.other_faculty_user = make_user("faculty911@cs17test.com")
		make_profile("Faculty", make_cohort("C911TEST"), cls.other_faculty_user, "Kabir Das")

	def setUp(self):
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.db.delete(CALL)
		self.tokens = 0
		self.heard = ""
		for method, fake in {
			"save_secret": lambda *args: "secret-1",
			"save_agent": lambda *args: "agent-1",
			"start_conversation": self.fake_token,
			"get_conversation": lambda *args: CONVERSATION,
			"get_recording": lambda *args: b"ID3 recording",
			"speak": lambda *args: b"ID3 tutor",
			"speak_together": lambda *args: b"ID3 story",
			"write_down": lambda *args: self.heard,
		}.items():
			patcher = patch.object(ElevenLabs, method, side_effect=fake)
			setattr(self, method, patcher.start())
			self.addCleanup(patcher.stop)
		self.set_settings()

	def fake_token(self, agent_id: str, user_id: str) -> dict:
		self.tokens += 1
		return {"token": "token", "conversation_id": f"conversation-{self.tokens}"}

	def set_settings(self, **values):
		settings = frappe.get_doc("CS17 English Settings")
		settings.update(
			{
				"elevenlabs_api_key": "el-test",
				"openrouter_api_key": "or-test",
				"safety_email": "safety@cs17test.com",
				"opens_at": "00:00:00",
				"closes_at": "23:59:59",
				"max_minutes": 3,
				**values,
			}
		)
		settings.save()

	def start_call(self) -> str:
		frappe.set_user(self.student_user)
		return english_call.start_call()["call"]

	def save_call(self, call: str, review: dict | None = None):
		reply = ai_reply(f"```json\n{frappe.as_json({**REVIEW, **(review or {})})}\n```\nNote: {{fixed}}")
		with patch("litellm.completion", return_value=reply) as completion:
			english_review.save_call(call)
			english_review.review_call(call)
		return completion

	def make_homework(self) -> tuple[str, dict, dict]:
		"""A reviewed call with the first sentence to say and the writing task."""
		call = self.start_call()
		self.save_call(call)
		lines = english_call.get_call(call)["homework"]
		return call, lines[0], lines[-1]

	def say(self, call: str, line: dict, heard: str, second_opinion: str = '{"is_right": false}') -> dict:
		self.heard = heard
		with patch("litellm.completion", return_value=ai_reply(second_opinion)) as self.completion:
			return english_homework.say_line(call, line["name"], RECORDING)

	def write(self, call: str, line: dict, **check) -> dict:
		reply = {"is_try": True, "better": "My battery ran out.", "note": "Good!", "concern": "", **check}
		with patch("litellm.completion", return_value=ai_reply(frappe.as_json(reply))):
			return english_homework.write_line(call, line["name"], "My battery run out.")

	def state(self) -> str:
		frappe.set_user(self.student_user)
		return english_call.get_my_english()["state"]

	def test_a_call_starts_with_the_students_level_and_todays_scenario(self):
		frappe.db.set_value("CS17 Profile", self.student, "english_level", "Pre-A1")
		frappe.set_user(self.student_user)

		started = english_call.start_call()

		self.assertEqual(started["variables"]["first_name"], "Aarav")
		self.assertEqual(started["variables"]["level"], "Pre-A1")
		self.assertIn("slowly", started["variables"]["level_rules"])
		self.assertEqual(started["variables"]["opening"], get_todays_scenario().opening)
		self.start_conversation.assert_called_once_with("agent-1", self.student)

	def test_no_call_starts_outside_the_daily_hour(self):
		self.set_settings(opens_at="00:00:00", closes_at="00:00:01")

		self.assertEqual(self.state(), "closed")
		self.assertRaises(frappe.ValidationError, english_call.start_call)

	def test_no_call_starts_without_a_safety_email(self):
		self.set_settings(safety_email=None)

		self.assertEqual(self.state(), "not_set_up")

	def test_a_finished_call_uses_up_the_day(self):
		self.save_call(self.start_call())

		self.assertEqual(self.state(), "done")

	def test_a_finished_call_is_still_done_after_the_hours_end(self):
		self.save_call(self.start_call())
		frappe.set_user("Administrator")
		self.set_settings(opens_at="00:00:00", closes_at="00:00:01")

		self.assertEqual(self.state(), "done")

	def test_a_call_is_done_before_its_record_comes(self):
		call = self.start_call()

		english_call.finish_call(call, seconds=20)
		self.assertEqual(self.state(), "open")
		english_call.finish_call(call, seconds=180)
		self.assertEqual(self.state(), "done")

	def test_a_miss_is_not_shown_as_right_when_the_step_is_done(self):
		call, line, _writing = self.make_homework()

		self.assertTrue(self.say(call, line, line["sentence"])["is_right"])
		missed = self.say(call, line, "nothing like it")

		self.assertTrue(missed["is_done"])
		self.assertFalse(missed["is_right"])

	def test_a_call_that_drops_at_once_can_be_tried_again_up_to_three_times(self):
		for _try in range(3):
			frappe.db.set_value(CALL, self.start_call(), "duration", 5)

		self.assertEqual(self.state(), "too_many_tries")
		self.assertRaises(frappe.ValidationError, english_call.start_call)

	def test_a_call_the_tutor_dropped_does_not_use_up_the_day(self):
		self.get_conversation.side_effect = lambda *args: {**CONVERSATION, "status": "failed"}

		self.save_call(self.start_call())

		self.assertEqual(self.state(), "open")

	def test_a_lost_connection_does_not_use_up_the_day(self):
		call = self.start_call()
		english_call.finish_call(call, dropped=True)
		self.save_call(call)

		self.assertEqual(self.state(), "open")

	def test_a_refused_token_leaves_no_call_behind(self):
		self.start_conversation.side_effect = requests.HTTPError("401")
		frappe.set_user(self.student_user)

		self.assertRaisesRegex(frappe.ValidationError, "did not pick up", english_call.start_call)
		self.assertEqual(frappe.db.count(CALL), 0)

	def test_the_transcript_recording_and_review_are_kept(self):
		call = self.start_call()
		self.save_call(call)

		details = english_call.get_call(call)

		self.assertEqual(details["status"], "Done")
		self.assertEqual([turn["role"] for turn in details["transcript"]], ["agent", "user"])
		self.assertEqual([row["better"] for row in details["corrections"]], ["He lost his charger."])
		english_call.play_recording(call)
		self.assertEqual(frappe.local.response.filecontent, b"ID3 recording")
		self.assertTrue(frappe.db.get_value("File", {"attached_to_name": call}, "is_private"))

	def test_a_silent_student_gets_no_review(self):
		call = self.start_call()
		silence = [CONVERSATION["transcript"][0], {"role": "user", "message": "...", "time_in_call_secs": 12}]
		self.get_conversation.side_effect = lambda *args: {**CONVERSATION, "transcript": silence}

		english_review.save_call(call)

		details = english_call.get_call(call)
		self.assertEqual(details["status"], "Done")
		self.assertEqual([turn["role"] for turn in details["transcript"]], ["agent"])

	def test_a_failed_review_keeps_the_record_and_is_tried_again(self):
		call = self.start_call()
		english_review.save_call(call)
		with patch("litellm.completion", side_effect=ValueError("busy")):
			self.assertRaises(ValueError, english_review.review_call, call)
		doc = frappe.get_doc(CALL, call)
		self.assertEqual(doc.status, "Reviewing")
		self.assertTrue(doc.recording)

		self.save_call(call)

		self.assertEqual(frappe.db.get_value(CALL, call, "status"), "Done")
		self.get_recording.assert_called_once()

	def test_a_call_nobody_joined_is_closed_after_its_token_ends(self):
		call = self.start_call()
		self.get_conversation.side_effect = lambda *args: {"status": "initiated"}
		english_review.save_call(call)
		self.assertEqual(frappe.db.get_value(CALL, call, "status"), "In Progress")
		frappe.db.set_value(CALL, call, "started_at", add_to_date(now_datetime(), minutes=-20))

		english_review.save_call(call)

		self.assertEqual(frappe.db.get_value(CALL, call, "status"), "Not Connected")

	def test_a_cancelled_call_is_closed_after_its_token_ends(self):
		call = self.start_call()
		missing = requests.Response()
		missing.status_code = 404
		self.get_conversation.side_effect = requests.HTTPError("404", response=missing)
		english_review.save_call(call)
		self.assertEqual(frappe.db.get_value(CALL, call, "status"), "In Progress")
		self.assertEqual(english_call.get_my_english()["calls"], [])
		frappe.db.set_value(CALL, call, "started_at", add_to_date(now_datetime(), minutes=-20))

		english_review.save_call(call)

		self.assertEqual(frappe.db.get_value(CALL, call, "status"), "Not Connected")

	def test_calls_left_open_are_picked_up_later(self):
		old = self.start_call()
		frappe.db.set_value(CALL, old, "started_at", add_to_date(now_datetime(), minutes=-10))
		self.start_call()

		with patch.object(english_review, "queue_save") as queue_save:
			english_review.save_unfinished_calls()

		queue_save.assert_called_once_with(old)

	def test_the_next_call_remembers_the_last_one(self):
		self.save_call(self.start_call())
		frappe.db.set_value(
			CALL, {"student": self.student}, "started_at", add_to_date(now_datetime(), days=-1)
		)

		memory = english_call.start_call()["variables"]["memory"]

		self.assertIn("Practise the past tense.", memory)
		self.assertIn("He lost his charger.", memory)
		self.assertIn("run out", memory)

	def test_only_the_student_and_their_faculty_can_open_a_call(self):
		call = self.start_call()
		self.save_call(call)

		frappe.set_user(self.other_user)
		self.assertRaises(frappe.DoesNotExistError, english_call.get_call, call)
		self.assertRaises(frappe.DoesNotExistError, english_call.play_recording, call)
		self.assertRaises(frappe.DoesNotExistError, english_call.finish_call, call)
		frappe.set_user(self.other_faculty_user)
		self.assertRaises(frappe.PermissionError, english_call.get_call, call)
		frappe.set_user(self.faculty_user)
		self.assertEqual(english_call.get_call(call)["name"], call)

	def test_a_concern_reaches_faculty_and_the_safety_email_but_not_the_student(self):
		call = self.start_call()
		with patch.object(english_review, "queue_safety_alert") as alert:
			self.save_call(call, {"concern": "The student said someone hits them."})
		alert.assert_called_once_with(self.student)
		with patch("frappe.sendmail") as sendmail:
			english_review.send_safety_alert(self.student)

		self.assertEqual(sendmail.call_args.kwargs["recipients"], ["safety@cs17test.com"])
		self.assertNotIn("hits", sendmail.call_args.kwargs["message"])
		self.assertNotIn("concern", english_call.get_call(call))
		self.assertNotIn("concern", english_call.get_my_english()["calls"][0])
		frappe.set_user(self.faculty_user)
		self.assertIn("hits", english_call.get_call(call)["concern"])

	def test_the_group_keeps_one_scenario_for_the_day_and_then_moves_on(self):
		first = get_todays_scenario().name
		call = self.start_call()
		self.assertEqual(get_todays_scenario().name, first)

		frappe.db.set_value(CALL, call, "started_at", add_to_date(now_datetime(), days=-1))

		self.assertNotEqual(get_todays_scenario().name, first)

	def test_new_stories_come_in_the_order_of_their_lessons(self):
		names = frappe.get_all(SCENARIO, {"enabled": 1}, pluck="name", order_by="creation desc", limit=3)
		frappe.db.set_value(SCENARIO, {"name": ["not in", names]}, "enabled", 0)
		for lesson, name in enumerate(names, start=1):
			frappe.db.set_value(SCENARIO, name, "lesson", lesson)

		played = []
		for days_ago in (3, 2, 1, 0):
			played.append(get_todays_scenario().name)
			frappe.db.set_value(
				CALL, self.start_call(), "started_at", add_to_date(now_datetime(), days=-days_ago)
			)

		self.assertEqual(played, [*names, names[0]])

	def test_a_story_without_a_lesson_comes_last(self):
		last = max(frappe.get_all(SCENARIO, pluck="lesson"))

		self.assertEqual(self.make_story().lesson, last + 1)

	def test_the_phrases_fit_the_students_level(self):
		self.play_today(
			self.make_story(easy_phrases="I am late.\n\n", harder_phrases="I overslept.\nSo sorry.")
		)

		self.assertEqual(english_call.start_call()["variables"]["todays_phrases"], "I am late.")
		frappe.db.set_value("CS17 Profile", self.student, "english_level", "B1")
		call = english_call.start_call()
		self.assertEqual(call["variables"]["todays_phrases"], "I overslept. / So sorry.")

		lesson = self.save_call(call["call"]).call_args.kwargs["messages"][1]["content"]
		self.assertEqual(frappe.parse_json(lesson)["phrases_planned_for_today"], "I overslept. / So sorry.")

	def test_a_storys_writing_task_is_given_to_everyone(self):
		self.play_today(self.make_story(writing_task="Say sorry to the driver."))

		call = self.start_call()
		self.save_call(call)

		self.assertEqual(english_call.get_call(call)["homework"][-1]["sentence"], "Say sorry to the driver.")

	def test_a_sentence_comes_back_after_a_week(self):
		for days_ago in range(5, 0, -1):
			call = self.start_call()
			better = f"This is day {6 - days_ago}."
			self.save_call(call, {"corrections": [{**REVIEW["corrections"][0], "better": better}]})
			frappe.db.set_value(CALL, call, "started_at", add_to_date(now_datetime(), days=-days_ago))

		variables = english_call.start_call()["variables"]

		self.assertEqual(variables["warm_up"], "This is day 5.")
		self.assertEqual(variables["second_warm_up"], "This is day 1.")

	def test_faculty_set_the_level_of_their_own_students_only(self):
		frappe.set_user(self.faculty_user)
		english_call.set_english_level(self.student, "B1")
		self.assertEqual(frappe.db.get_value("CS17 Profile", self.student, "english_level"), "B1")
		self.assertRaises(frappe.ValidationError, english_call.set_english_level, self.student, "C2")
		frappe.set_user(self.other_faculty_user)
		self.assertRaises(frappe.PermissionError, english_call.set_english_level, self.student, "A1")

	def test_faculty_set_the_hours_of_the_calls(self):
		frappe.set_user(self.faculty_user)
		self.assertEqual(
			english_call.set_call_hours("09:30", "20:15"), {"opens_at": "09:30", "closes_at": "20:15"}
		)
		self.assertRaises(frappe.ValidationError, english_call.set_call_hours, "20:15", "09:30")
		self.assertEqual(english_call.get_call_hours(), {"opens_at": "09:30", "closes_at": "20:15"})

		frappe.set_user(self.student_user)
		self.assertEqual(english_call.get_my_english()["opens_at"], "9:30 AM")
		self.assertRaises(frappe.PermissionError, english_call.set_call_hours, "00:00", "23:00")
		self.assertRaises(frappe.PermissionError, english_call.get_call_hours)

	def test_the_agent_is_updated_only_when_its_settings_change(self):
		self.set_settings()
		self.save_agent.reset_mock()
		settings = frappe.get_doc("CS17 English Settings")
		settings.opens_at = "01:00:00"
		settings.save()
		self.save_agent.assert_not_called()

		settings.max_minutes = 5
		settings.save()

		config = self.save_agent.call_args.args[1]
		self.assertEqual(config["conversation_config"]["conversation"]["max_duration_seconds"], 300)
		self.assertEqual(config["conversation_config"]["turn"]["silence_end_call_timeout"], -1)
		tools = config["conversation_config"]["agent"]["prompt"]["tools"]
		self.assertEqual(
			[tool["name"] for tool in tools], ["end_call", "skip_turn", "open_scene", "close_scene"]
		)

	def test_every_scenario_is_ready_to_use(self):
		for name in frappe.get_all(SCENARIO, pluck="name"):
			scenario = frappe.get_doc(SCENARIO, name)
			scenario.validate()
			self.assertTrue(scenario.opening and scenario.task and scenario.partner)
			self.assertTrue(scenario.easy_phrases and scenario.harder_phrases and scenario.writing_task)
			self.assertNotIn("{", main_part(scenario))

	def test_a_call_leaves_sentences_to_say_and_a_writing_task(self):
		self.play_today(self.make_story())
		call = self.start_call()
		self.save_call(call)
		english_homework.narrate_homework(call)

		lines = english_call.get_call(call)["homework"]

		self.assertEqual(
			[(line["kind"], line["sentence"]) for line in lines],
			[
				("Say", "He lost his charger."),
				("Say", "My battery ran out."),
				("Write", "Write about a day when something ran out."),
			],
		)
		self.assertEqual(lines[0]["pieces"], [{"text": "He lost", "meaning": "उसने खो दिया"}])
		self.assertEqual([line["has_audio"] for line in lines], [True, True, False])
		english_homework.play_line(call, lines[0]["name"])
		self.assertEqual(frappe.local.response.filecontent, b"ID3 tutor")

	def test_a_sentence_said_well_is_done_whatever_its_capitals_and_commas(self):
		call, line, _task = self.make_homework()

		answer = self.say(call, line, "he lost, his charger")

		self.assertTrue(answer["is_done"])
		self.assertEqual(english_call.get_my_english()["progress"]["sentences"], 1)

	def test_a_missed_word_is_named_and_the_third_try_moves_on(self):
		call, line, _task = self.make_homework()

		first = self.say(call, line, "He his charger")
		self.assertFalse(first["is_done"])
		self.assertIn("lost", first["feedback"])
		self.say(call, line, "He his")

		self.assertTrue(self.say(call, line, "He")["is_done"])
		recordings = frappe.get_all(
			"File", {"attached_to_name": call, "file_name": ["like", "english-answer-%"]}
		)
		self.assertEqual(len(recordings), 3)

	def test_an_unheard_or_cut_recording_is_not_called_nearly_right(self):
		call, line, _task = self.make_homework()

		self.assertIn("did not hear you", self.say(call, line, "")["feedback"])
		self.assertIn("most of it", self.say(call, line, "Not Sony.")["feedback"])

	def test_a_sentence_is_right_however_its_words_are_spaced(self):
		for sentence, heard in (
			("I can log in to my phone.", "I can log into my phone."),
			("I cannot log in to one tool.", "I can not log into one tool."),
			("Put it into my bag.", "Put it in to my bag."),
		):
			self.assertEqual(compare(sentence, heard), (True, []), heard)

		self.assertEqual(
			compare("I can log in to my phone.", "Log my phone."), (False, ["I", "can", "in", "to"])
		)

	def test_a_misheard_sentence_gets_a_second_opinion(self):
		call, line, _task = self.make_homework()

		unclear = self.say(call, line, "He lost his charges.", "I cannot say.")
		self.assertFalse(unclear["is_right"])
		self.assertIn("charger", unclear["feedback"])

		misheard = self.say(call, line, "He lost his charges.", '{"is_right": true}')
		self.assertTrue(misheard["is_right"])
		self.assertTrue(misheard["is_done"])
		self.assertTrue(english_call.get_call(call)["homework"][0]["is_right"])

	def test_no_second_opinion_is_asked_when_the_answer_is_clear(self):
		call, line, _task = self.make_homework()

		for heard in ("He lost his charger.", "", "Not Sony."):
			self.say(call, line, heard, '{"is_right": true}')
			self.completion.assert_not_called()

	def test_an_answer_does_not_undo_the_audio_made_meanwhile(self):
		call, line, _task = self.make_homework()

		def heard(*args):
			english_homework.narrate_homework(call)
			return "He lost his charger."

		self.write_down.side_effect = heard

		english_homework.say_line(call, line["name"], RECORDING)

		self.assertTrue(english_call.get_call(call)["homework"][0]["has_audio"])

	def test_writing_is_corrected_and_an_empty_try_is_not_done(self):
		call, _line, task = self.make_homework()

		self.assertFalse(self.write(call, task, is_try=False)["is_done"])
		answer = self.write(call, task)

		self.assertTrue(answer["is_done"])
		self.assertIn("My battery ran out.", answer["feedback"])

	def test_worrying_writing_is_marked_for_faculty(self):
		call, _line, task = self.make_homework()

		with patch("frappe.enqueue") as enqueue:
			answer = self.write(call, task, concern="The student wrote that someone hits them.")

		self.assertEqual(enqueue.call_args.kwargs["student"], self.student)
		self.assertNotIn("concern", answer)
		self.assertIn("hits", frappe.db.get_value(CALL, call, "concern"))

	def test_the_next_call_warms_up_with_the_sentence_that_was_hard(self):
		call, line, _task = self.make_homework()
		self.say(call, line, "He lost his charger.")
		frappe.db.set_value(CALL, call, "started_at", add_to_date(now_datetime(), days=-1))

		variables = english_call.start_call()["variables"]

		self.assertEqual(variables["warm_up"], "My battery ran out.")
		self.assertEqual(variables["second_warm_up"], "He lost his charger.")
		self.assertEqual(variables["known_words"], "run out")

	def test_only_the_student_can_answer_and_only_their_faculty_can_listen(self):
		call, line, _task = self.make_homework()
		self.say(call, line, "He lost his charger.")

		frappe.set_user(self.other_user)
		self.assertRaises(frappe.DoesNotExistError, self.say, call, line, "He lost his charger.")
		self.assertRaises(frappe.DoesNotExistError, english_homework.play_line, call, line["name"], "student")
		frappe.set_user(self.faculty_user)
		english_homework.play_line(call, line["name"], "student")
		self.assertTrue(frappe.local.response.filecontent)

	def test_a_story_told_by_oscar_has_his_voice_and_name_throughout(self):
		settings = frappe.get_doc("CS17 English Settings")
		story = self.make_story(character="Oscar")
		scenario = story.name
		narrate(scenario)
		self.assertEqual(self.speak_together.call_args.args[0][0]["voice_id"], settings.oscar_voice_id)

		self.play_today(story)
		started = english_call.start_call()
		self.assertEqual(started["voice_id"], settings.oscar_voice_id)
		self.assertEqual(started["variables"]["tutor_name"], "Oscar")
		self.assertEqual(english_call.get_my_english()["scenario"]["character"], "Oscar")

		# A story can change its character later. The call that was made keeps the one it had.
		frappe.db.set_value(SCENARIO, scenario, "character", "Maya")
		self.save_call(started["call"])
		english_homework.narrate_homework(started["call"])
		self.assertEqual(self.speak.call_args.args[1], settings.oscar_voice_id)
		self.assertEqual(english_call.get_call(started["call"])["character"], "Oscar")

	def test_the_prompt_uses_only_words_a_call_gives_it(self):
		frappe.set_user(self.student_user)
		given = set(english_call.start_call()["variables"])

		self.assertEqual(set(re.findall(r"{{(\w+)}}", PROMPT + FIRST_MESSAGE)), given)

	def test_a_new_voice_is_used_only_for_that_characters_stories(self):
		stories = frappe.get_all(SCENARIO, pluck="name", order_by="creation")
		frappe.db.set_value(
			SCENARIO, {"name": ["in", stories]}, {"story_audio": "/x.mp3", "character": "Maya"}
		)
		frappe.db.set_value(SCENARIO, stories[0], "character", "Oscar")

		with patch("cs17_portal.english_stories.narrate") as narrated, patch.object(frappe.db, "commit"):
			narrate_stories(["Oscar"])

		narrated.assert_called_once_with(stories[0])

	def test_one_story_that_fails_does_not_stop_the_others(self):
		frappe.db.set_value(SCENARIO, {"lesson": [">", 0]}, "story_audio", "/x.mp3")
		first, second = frappe.get_all(SCENARIO, pluck="name", order_by="lesson asc", limit=2)
		frappe.db.set_value(SCENARIO, {"name": ["in", [first, second]]}, "story_audio", None)
		self.speak_together.side_effect = [requests.HTTPError("500"), b"ID3 story"]

		with patch.object(frappe.db, "commit"):
			narrate_stories()

		self.assertFalse(frappe.db.get_value(SCENARIO, first, "story_audio"))
		self.assertTrue(frappe.db.get_value(SCENARIO, second, "story_audio"))

	def test_a_busy_elevenlabs_is_asked_again(self):
		busy, ready = requests.Response(), requests.Response()
		busy.status_code, ready.status_code = 429, 200
		with (
			patch("cs17_portal.elevenlabs.requests.request", side_effect=[busy, ready]) as request,
			patch("cs17_portal.elevenlabs.time.sleep"),
		):
			self.assertIs(ElevenLabs("key").send("GET", "user"), ready)
			self.assertEqual(request.call_count, 2)
			request.side_effect = [busy] * 4
			self.assertRaises(requests.HTTPError, ElevenLabs("key").send, "GET", "user")

	def make_story(self, **values) -> "frappe.model.document.Document":
		return frappe.get_doc(
			{
				"doctype": SCENARIO,
				"title": "The late bus",
				"character": "Maya",
				"story": "Asha waits. [tense] No bus!\nDriver: [angry] Get in, quick!",
				"roles": [{"role": "Driver", "voice": "Man"}],
				"opening": "Who is late?",
				"partner": "Driver",
				"student_role": "Asha",
				"partner_line": "[angry] Where is your ticket?",
				"task": "The driver calms down.",
				**values,
			}
		).insert()

	def play_today(self, story) -> dict:
		frappe.db.set_value(SCENARIO, {"name": ["!=", story.name]}, "enabled", 0)
		frappe.set_user(self.student_user)
		return english_call.get_my_english()["scenario"]

	def test_each_person_in_a_story_has_a_voice_and_a_tone(self):
		story = self.make_story()

		narrate(story.name)

		tutor, driver = self.speak_together.call_args.args[0]
		self.assertTrue(tutor["text"].endswith("Asha waits. [tense] No bus!"))
		self.assertTrue(driver["text"].endswith("[angry] Get in, quick!"))
		self.assertEqual(driver["voice_id"], frappe.db.get_value("CS17 English Voice", "Man", "voice_id"))
		self.assertNotEqual(tutor["voice_id"], driver["voice_id"])

	def test_students_read_who_speaks_but_not_the_tone(self):
		shown = self.play_today(self.make_story())

		self.assertEqual(
			shown["story"],
			[{"role": None, "text": "Asha waits. No bus!"}, {"role": "Driver", "text": "Get in, quick!"}],
		)
		self.assertEqual(shown["scene"], {"role": "Driver", "student_role": "Asha", "look": "Bear"})

	def test_the_person_in_the_scene_has_a_voice_of_their_own_in_the_call(self):
		self.play_today(self.make_story())

		started = english_call.start_call()

		self.assertNotEqual(started["partner_voice"]["voice_id"], started["voice_id"])
		self.assertIn("<Partner>[angry] Where is your ticket?</Partner>", started["variables"]["main_part"])
		self.assertEqual(english_call.get_call(started["call"])["partner"], "Driver")

	def test_a_story_without_a_scene_is_only_talked_about(self):
		self.assertIsNone(
			self.play_today(self.make_story(partner=None, student_role=None, partner_line=None))["scene"]
		)

		started = english_call.start_call()

		self.assertIsNone(started["partner_voice"])
		self.assertNotIn("open_scene", started["variables"]["main_part"])

	def test_a_person_without_a_voice_is_refused(self):
		self.assertRaisesRegex(frappe.ValidationError, "Driver", self.make_story, roles=[])
		self.assertRaises(frappe.ValidationError, self.make_story, partner="Conductor")

	def test_a_story_is_read_again_only_when_it_sounds_different(self):
		self.make_story()
		story = frappe.get_doc(SCENARIO, "The late bus")

		story.task = "The driver laughs."
		story.save()
		self.assertFalse(story.sounds_different())
		story.roles[0].voice = "Young man"
		story.save()
		self.assertTrue(story.sounds_different())

	def test_the_transcript_says_who_the_tutor_was(self):
		turn = "[warmly] Good! <Partner>[worried] Hello, support?</Partner>"
		self.get_conversation.side_effect = lambda *args: {
			**CONVERSATION,
			"transcript": [{"role": "agent", "message": turn, "time_in_call_secs": 1}],
		}
		call = self.start_call()

		english_review.save_call(call)

		self.assertEqual(
			[(line["text"], line["is_partner"]) for line in english_call.get_call(call)["transcript"]],
			[("Good!", False), ("Hello, support?", True)],
		)

	def test_a_new_voice_replaces_the_story_audio(self):
		scenario = self.make_story().name
		narrate(scenario)
		self.speak_together.side_effect = lambda *args: b"ID3 new voice"

		narrate(scenario)

		files = frappe.get_all(
			"File", {"attached_to_name": scenario, "attached_to_field": "story_audio"}, pluck="file_url"
		)
		self.assertEqual(files, [frappe.db.get_value(SCENARIO, scenario, "story_audio")])
		frappe.set_user(self.student_user)
		english_call.play_story(scenario)
		self.assertEqual(frappe.local.response.filecontent, b"ID3 new voice")
