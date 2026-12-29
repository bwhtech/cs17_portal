"""The daily English call: what a student can start, and what they and their faculty see afterwards."""

import frappe
import requests
from frappe import _
from frappe.utils import format_time, now_datetime, nowdate, to_timedelta

from cs17_portal.api import get_current_faculty, require_current_student
from cs17_portal.english_script import split_story, without_tone
from cs17_portal.english_stories import CALL, SCENARIO, get_todays_scenario
from cs17_portal.english_tutor import (
	CHARACTERS,
	DEFAULT_LEVEL,
	FIRST_WARM_UP,
	LEVELS,
	main_part,
	partner_voice,
	todays_phrases,
)
from cs17_portal.guardian import require_faculty_for_student

MAX_TRIES_A_DAY = 3
# A shorter call, such as one with a broken microphone, does not use up the day's call. Nor does a dropped one.
SHORTEST_CALL_SECONDS = 30
# The tutor needs this long to teach two new phrases and say goodbye.
WRAP_UP_SECONDS = 75
CALLS_TO_REMEMBER = 3
# With five calls a week, a sentence comes back once more a week later, before it is forgotten.
CALLS_IN_A_WEEK = 5


@frappe.whitelist(methods=["GET"])
def get_my_english() -> dict:
	student = require_current_student()
	settings = frappe.get_cached_doc("CS17 English Settings")
	scenario = get_todays_scenario()
	return {
		"state": call_state(student, settings, scenario),
		"opens_at": format_time(settings.opens_at, "h:mm a"),
		"closes_at": format_time(settings.closes_at, "h:mm a"),
		"max_minutes": settings.max_minutes,
		"scenario": scenario and describe_scenario(scenario),
		"calls": list_calls(student),
		"progress": get_progress(student),
	}


@frappe.whitelist(methods=["POST"])
def start_call() -> dict:
	student = require_current_student()
	# Two tabs starting at once must not both pass the check below.
	profile = frappe.db.get_value(
		"CS17 Profile", student, ["first_name", "english_level"], as_dict=True, for_update=True
	)
	settings = frappe.get_cached_doc("CS17 English Settings")
	scenario = get_todays_scenario()
	if call_state(student, settings, scenario) != "open":
		frappe.throw(_("You cannot start a call right now."))

	level = profile.english_level or DEFAULT_LEVEL
	tutor = CHARACTERS[scenario.character]
	recent_calls = get_recent_calls(student)
	warm_up, second_warm_up = get_warm_up(recent_calls)
	try:
		conversation = settings.elevenlabs().start_conversation(settings.agent_id, student)
	except requests.RequestException:
		frappe.log_error(title=_("English call failed to start"))
		frappe.throw(_("{0} did not pick up. Try again in a minute.").format(scenario.character))
	call = frappe.get_doc(
		{
			"doctype": CALL,
			"student": student,
			"scenario": scenario.name,
			"character": scenario.character,
			"partner": scenario.partner,
			"level": level,
			"started_at": now_datetime(),
			"conversation_id": conversation["conversation_id"],
		}
	).insert(ignore_permissions=True)
	return {
		"call": call.name,
		"token": conversation["token"],
		"voice_id": settings.voice_of(scenario.character),
		"partner_voice": partner_voice(scenario),
		"wrap_up_after": max(30, settings.max_minutes * 60 - WRAP_UP_SECONDS),
		"max_seconds": settings.max_minutes * 60,
		"variables": {
			"tutor_name": scenario.character,
			"tutor_gender": tutor["gender"],
			"tutor_hindi": tutor["hindi"],
			"first_name": profile.first_name,
			"level": level,
			"level_rules": LEVELS[level]["rules"],
			"max_words": LEVELS[level]["max_words"],
			"story": without_tone(scenario.story),
			"opening": scenario.opening,
			"main_part": main_part(scenario),
			"memory": get_memory(recent_calls[:CALLS_TO_REMEMBER]),
			"warm_up": warm_up,
			"second_warm_up": second_warm_up,
			"todays_phrases": todays_phrases(scenario, level),
			"known_words": ", ".join(get_known_words(student)) or "none yet",
		},
	}


@frappe.whitelist(methods=["POST"])
def finish_call(call: str, dropped: bool = False, seconds: int = 0) -> None:
	if frappe.db.get_value(CALL, call, "student") != require_current_student():
		frappe.throw(_("Call not found"), frappe.DoesNotExistError)
	# Only the browser knows of a drop: ElevenLabs records a lost connection as if the student hung up.
	# Its length holds until the record comes, or the page would offer a second call for a minute.
	frappe.db.set_value(
		CALL, {"name": call, "status": "In Progress"}, {"dropped": int(dropped), "duration": seconds}
	)
	queue_save(call)


@frappe.whitelist(methods=["GET"])
def get_call(call: str) -> dict:
	doc = get_readable_call(call)
	details = {
		"name": doc.name,
		"scenario": doc.scenario,
		"character": doc.character,
		"partner": doc.partner,
		"status": doc.status,
		"started_at": doc.started_at,
		"duration": doc.duration,
		"level": doc.level,
		"has_recording": bool(doc.recording),
		"transcript": frappe.parse_json(doc.transcript) or [],
		"praise": doc.praise,
		"corrections": frappe.parse_json(doc.corrections) or [],
		"words": frappe.parse_json(doc.words) or [],
		"homework": [describe_line(row) for row in doc.homework],
	}
	if is_faculty():
		details |= {"concern": doc.concern, "suggested_level": doc.suggested_level}
	return details


@frappe.whitelist(methods=["GET"])
def play_recording(call: str) -> None:
	doc = get_readable_call(call)
	send_audio(CALL, doc.name, doc.recording)


@frappe.whitelist(methods=["GET"])
def play_story(scenario: str) -> None:
	if not is_faculty():
		require_current_student()
	send_audio(SCENARIO, scenario, frappe.db.get_value(SCENARIO, scenario, "story_audio"))


@frappe.whitelist(methods=["GET"])
def get_student_english(student: str) -> dict:
	require_faculty_for_student(student)
	return {
		"level": frappe.db.get_value("CS17 Profile", student, "english_level") or DEFAULT_LEVEL,
		"levels": list(LEVELS),
		"calls": list_calls(student, extra_fields=["concern", "suggested_level"]),
	}


@frappe.whitelist(methods=["POST"])
def set_english_level(student: str, level: str) -> None:
	require_faculty_for_student(student)
	if level not in LEVELS:
		frappe.throw(_("{0} is not an English level.").format(level))
	frappe.db.set_value("CS17 Profile", student, "english_level", level)


@frappe.whitelist(methods=["GET"])
def get_call_hours() -> dict:
	get_current_faculty()
	settings = frappe.get_cached_doc("CS17 English Settings")
	return {field: format_time(settings.get(field), "HH:mm") for field in ("opens_at", "closes_at")}


@frappe.whitelist(methods=["POST"])
def set_call_hours(opens_at: str, closes_at: str) -> dict:
	get_current_faculty()
	settings = frappe.get_doc("CS17 English Settings")
	settings.update({"opens_at": opens_at, "closes_at": closes_at})
	settings.save(ignore_permissions=True)
	return get_call_hours()


def describe_scenario(scenario) -> dict:
	looks = {
		row.role: frappe.get_cached_value("CS17 English Voice", row.voice, "look") for row in scenario.roles
	}
	return {
		"name": scenario.name,
		"title": scenario.title,
		"character": scenario.character,
		"story": [{**line, "text": without_tone(line["text"])} for line in split_story(scenario.story)],
		"has_audio": bool(scenario.story_audio),
		"scene": scenario.partner
		and {
			"role": scenario.partner,
			"student_role": scenario.student_role,
			"look": looks[scenario.partner],
		},
	}


def call_state(student: str, settings, scenario: "frappe._dict | None") -> str:
	if not (settings.is_ready() and scenario):
		return "not_set_up"
	today = frappe.get_all(
		CALL, filters={"student": student, "started_at": [">=", nowdate()]}, fields=["duration", "dropped"]
	)
	# Before the hours: the review of a late call comes after they end.
	if any(call.duration >= SHORTEST_CALL_SECONDS and not call.dropped for call in today):
		return "done"
	time_now = to_timedelta(now_datetime().strftime("%H:%M:%S"))
	if not to_timedelta(settings.opens_at) <= time_now < to_timedelta(settings.closes_at):
		return "closed"
	return "open" if len(today) < MAX_TRIES_A_DAY else "too_many_tries"


def list_calls(student: str, extra_fields: list[str] | None = None) -> list:
	calls = frappe.get_all(
		CALL,
		filters={"student": student, "status": ["!=", "Not Connected"]},
		fields=["name", "scenario", "status", "started_at", "duration", "level", *(extra_fields or [])],
		order_by="started_at desc",
		limit=60,
	)
	# Without a length, a call has just been cancelled or is still going on.
	calls = [call for call in calls if call.duration or call.status != "In Progress"]
	lines = frappe.get_all(
		"CS17 English Homework Line",
		filters={"parent": ["in", [call.name for call in calls] or [""]], "parenttype": CALL},
		fields=["parent", "is_done"],
	)
	for call in calls:
		done = [line.is_done for line in lines if line.parent == call.name]
		call.homework_total, call.homework_done = len(done), sum(done)
	return calls


def get_memory(calls: list) -> str:
	lines = []
	for call in calls:
		if call.remember:
			lines.append(call.remember)
		lines += [
			f'They said "{row["said"]}". Better: "{row["better"]}".'
			for row in frappe.parse_json(call.corrections) or []
		]
	words = [row["word"] for call in calls for row in frappe.parse_json(call.words) or []]
	if words:
		lines.append(f"New phrases to bring back into the talk: {', '.join(words)}.")
	return "\n".join(lines) or "This is their first call."


def get_recent_calls(student: str) -> list:
	return frappe.get_all(
		CALL,
		filters={"student": student, "status": "Done"},
		fields=["name", "remember", "corrections", "words"],
		order_by="started_at desc",
		limit=CALLS_IN_A_WEEK,
	)


def get_warm_up(calls: list) -> list[str]:
	"""One sentence of the last homework and one from a week ago, or else two of the last."""
	last = hardest_sentences(calls[0].name) if calls else []
	week_ago = hardest_sentences(calls[-1].name) if len(calls) == CALLS_IN_A_WEEK else []
	return list(dict.fromkeys([*last[:1], *week_ago[:1], *last[1:], *FIRST_WARM_UP]))[:2]


def hardest_sentences(call: str) -> list[str]:
	return frappe.get_all(
		"CS17 English Homework Line",
		filters={"parent": call, "parenttype": CALL, "kind": "Say"},
		order_by="is_done asc, tries desc, idx asc",
		pluck="sentence",
	)


def get_known_words(student: str) -> list[str]:
	calls = frappe.get_all(
		CALL,
		filters={"student": student, "status": "Done", "words": ["is", "set"]},
		order_by="started_at desc",
		pluck="words",
		limit=100,
	)
	return list(dict.fromkeys(row["word"] for words in calls for row in frappe.parse_json(words) or []))


def get_progress(student: str) -> dict:
	calls = frappe.get_all(
		CALL, filters={"student": student, "status": "Done"}, fields=["name", "duration"], limit=0
	)
	return {
		"calls": len(calls),
		"minutes": round(sum(call.duration for call in calls) / 60),
		"phrases": len(get_known_words(student)),
		"sentences": frappe.db.count(
			"CS17 English Homework Line",
			{"parent": ["in", [call.name for call in calls] or [""]], "kind": "Say", "is_done": 1},
		),
	}


def get_readable_call(call: str) -> "frappe.model.document.Document":
	doc = frappe.get_doc(CALL, call)
	if is_faculty():
		require_faculty_for_student(doc.student)
	elif doc.student != require_current_student():
		frappe.throw(_("Call not found"), frappe.DoesNotExistError)
	return doc


def is_faculty() -> bool:
	return bool(frappe.db.exists("CS17 Profile", {"user": frappe.session.user, "profile_type": "Faculty"}))


def describe_line(row) -> dict:
	return {
		"name": row.name,
		"kind": row.kind,
		"sentence": row.sentence,
		"meaning": row.meaning,
		"pieces": frappe.parse_json(row.pieces) or [],
		"has_audio": bool(row.audio),
		"answer": row.answer,
		"has_answer_audio": bool(row.answer_audio),
		"feedback": row.feedback,
		"tries": row.tries,
		"is_done": bool(row.is_done),
		# A step can be done without a right answer: after enough tries, or in later practice.
		"is_right": bool(row.is_right if row.kind == "Say" else row.is_done),
	}


def queue_save(call: str) -> None:
	frappe.enqueue(
		"cs17_portal.english_review.save_call",
		queue="long",
		job_id=f"english-call-{call}",
		deduplicate=True,
		enqueue_after_commit=True,
		call=call,
	)


def send_audio(doctype: str, name: str, file_url: str | None) -> None:
	name = file_url and frappe.db.get_value(
		"File", {"file_url": file_url, "attached_to_doctype": doctype, "attached_to_name": name}
	)
	if not name:
		frappe.throw(_("Recording not found"), frappe.DoesNotExistError)
	file = frappe.get_doc("File", name)
	frappe.local.response.filename = file.file_name
	frappe.local.response.filecontent = file.get_content(encodings=())
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"
