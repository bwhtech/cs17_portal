# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

from types import SimpleNamespace
from unittest.mock import patch

import frappe
import litellm
from frappe.tests import IntegrationTestCase

from cs17_portal import api
from cs17_portal.tests.test_api import make_assignment, make_cohort, make_profile, make_submission, make_user


def set_ai_settings(model: str, api_key: str, other_models: str = "") -> None:
	settings = frappe.get_doc("CS17 AI Settings")
	settings.model = model
	settings.other_models = other_models
	settings.api_key = api_key
	settings.save(ignore_permissions=True)


def ai_reply(content: str) -> SimpleNamespace:
	return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


class TestCheckSubmission(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()

		cohort = make_cohort("C180TEST")
		cls.faculty_user = make_user("faculty180@cs17test.com")
		cls.faculty = make_profile("Faculty", cohort, cls.faculty_user, "Faculty 180")
		cls.student_user = make_user("student180@cs17test.com")
		student = make_profile("Student", cohort, cls.student_user, "Student 180")

		cls.marks_assignment = make_assignment(cohort, "Python Task 180", "Python", 20)
		frappe.db.set_value("CS17 Assignment", cls.marks_assignment, "remarks", "Marks")
		cls.submission = make_submission(cls.marks_assignment, student, "Student 180", "Python Task 180")
		other_student = make_profile("Student", cohort, make_user("student181@cs17test.com"), "Student 181")
		cls.other_submission = make_submission(
			cls.marks_assignment, other_student, "Student 181", "Python Task 180"
		)

		grade_assignment = make_assignment(cohort, "Python Task 181", "Python", 20)
		frappe.db.set_value("CS17 Assignment", grade_assignment, "remarks", "Grade")
		cls.graded_submission = make_submission(grade_assignment, student, "Student 180", "Python Task 181")

		tested_assignment = frappe.get_doc(
			"CS17 Assignment", make_assignment(cohort, "Python Task 183", "Python", 20)
		)
		tested_assignment.append("test_cases", {"input": "3\n", "expected_output": "9\n"})
		tested_assignment.save(ignore_permissions=True)
		frappe.db.set_value("CS17 Assignment", tested_assignment.name, "remarks", "Marks")
		cls.tested_submission = make_submission(
			tested_assignment.name, student, "Student 180", "Python Task 183"
		)

	def setUp(self):
		set_ai_settings("openai/gpt-5", "sk-test")
		self.addCleanup(set_ai_settings, "", "")
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(self.faculty_user)

	def test_get_assignment_submissions_says_a_python_assignment_can_be_checked_with_ai(self):
		assignment = api.get_assignment_submissions(self.marks_assignment)["assignment"]

		self.assertTrue(assignment.can_check_with_ai)

	def test_get_assignment_submissions_says_a_not_graded_assignment_cannot_be_checked_with_ai(self):
		assignment = make_assignment(make_cohort("C180TEST"), "Python Task 182", "Python", 0)
		frappe.db.set_value("CS17 Assignment", assignment, {"assignment_type": "Not Graded", "remarks": ""})

		self.assertFalse(api.get_assignment_submissions(assignment)["assignment"].can_check_with_ai)

	def test_check_submission_keeps_the_marks_within_the_maximum(self):
		with patch("litellm.completion", return_value=ai_reply('{"marks_obtained": 25, "remarks": "Good"}')):
			self.assertEqual(api.check_submission(self.submission, [])["marks_obtained"], 20)

	def test_check_submission_drops_a_grade_outside_the_letter_grades(self):
		with patch("litellm.completion", return_value=ai_reply('{"grade": "A+", "remarks": "Good"}')):
			self.assertIsNone(api.check_submission(self.graded_submission, [])["grade"])

	def test_check_submission_keeps_a_letter_grade_when_the_grading_scale_uses_other_letters(self):
		with (
			patch("cs17_portal.api.get_grade_bands", return_value=[{"grade": "B1", "min_percent": 0}]),
			patch("litellm.completion", return_value=ai_reply('{"grade": "B", "remarks": "Good"}')),
		):
			self.assertEqual(api.check_submission(self.graded_submission, [])["grade"], "B")

	def test_check_submission_leaves_the_student_out_of_the_prompt(self):
		with patch("litellm.completion", return_value=ai_reply("{}")) as completion:
			api.check_submission(self.submission, [])

		prompt = frappe.as_json(completion.call_args.kwargs["messages"])
		self.assertNotIn("Student 180", prompt)
		self.assertNotIn(self.student_user, prompt)

	def test_check_submission_saves_no_grade(self):
		with patch("litellm.completion", return_value=ai_reply('{"marks_obtained": 15, "remarks": "Good"}')):
			api.check_submission(self.submission, [])

		self.assertFalse(frappe.db.exists("CS17 Assignment Grade", {"submission": self.submission}))

	def test_check_submission_sends_the_test_results_to_the_model(self):
		with patch("litellm.completion", return_value=ai_reply("{}")) as completion:
			api.check_submission(self.tested_submission, [{"passed": False, "output": "6\n"}])

		prompt = completion.call_args.kwargs["messages"][1]["content"].split("\n\n<student_code>")[0]
		test_case = frappe.parse_json(prompt)["test_cases"][0]
		self.assertEqual((test_case["passed"], test_case["output"]), (False, "6\n"))

	def test_check_submission_refuses_test_results_that_do_not_match_the_tests(self):
		self.assertRaisesRegex(
			frappe.ValidationError, "^Run the tests again", api.check_submission, self.tested_submission, []
		)

	def test_check_submission_uses_the_faculty_ai_model(self):
		set_ai_settings("openai/gpt-5", "sk-test", "anthropic/claude-opus-5-5")
		api.set_my_ai_model("anthropic/claude-opus-5-5")
		self.addCleanup(frappe.db.set_value, "CS17 Profile", self.faculty, "ai_model", None)
		with patch("litellm.completion", return_value=ai_reply("{}")) as completion:
			api.check_submission(self.submission, [])

		self.assertEqual(completion.call_args.kwargs["model"], "anthropic/claude-opus-5-5")

	def test_check_submission_uses_the_default_once_the_faculty_ai_model_is_removed(self):
		frappe.db.set_value("CS17 Profile", self.faculty, "ai_model", "anthropic/claude-opus-5-5")
		self.addCleanup(frappe.db.set_value, "CS17 Profile", self.faculty, "ai_model", None)
		with patch("litellm.completion", return_value=ai_reply("{}")) as completion:
			api.check_submission(self.submission, [])

		self.assertEqual(completion.call_args.kwargs["model"], "openai/gpt-5")

	def test_set_my_ai_model_refuses_a_model_that_is_not_in_settings(self):
		self.assertRaises(frappe.ValidationError, api.set_my_ai_model, "openai/gpt-5-pro")

	def test_check_submission_refuses_before_a_model_and_key_are_set(self):
		set_ai_settings("", "")
		with patch("litellm.completion") as completion:
			self.assertRaises(frappe.ValidationError, api.check_submission, self.submission, [])

		completion.assert_not_called()

	def test_check_submission_turns_a_provider_error_into_a_plain_message(self):
		with (
			patch(
				"litellm.completion", side_effect=Exception("litellm.AuthenticationError: invalid x-api-key")
			),
			patch.object(frappe, "log_error"),
		):
			self.assertRaisesRegex(
				frappe.ValidationError,
				"^The AI model did not answer",
				api.check_submission,
				self.submission,
				[],
			)

	def test_check_submission_says_a_busy_provider_is_busy(self):
		busy = litellm.ServiceUnavailableError(
			message="This model is currently experiencing high demand", llm_provider="gemini", model="gemini"
		)
		with patch("litellm.completion", side_effect=busy), patch.object(frappe, "log_error"):
			self.assertRaisesRegex(
				frappe.ValidationError, "^The AI model is busy", api.check_submission, self.submission, []
			)

	def test_check_submissions_queues_a_job_for_each_ungraded_submission_only(self):
		grade = api.grade_submission(self.other_submission, marks_obtained=10)["name"]
		self.addCleanup(frappe.delete_doc, "CS17 Assignment Grade", grade, ignore_permissions=True)

		with patch("frappe.enqueue") as enqueue:
			counts = api.check_submissions([self.submission, self.other_submission], {})

		self.assertEqual(counts, {"queued": 1, "skipped": 1})
		self.assertEqual([call.kwargs["submission"] for call in enqueue.call_args_list], [self.submission])

	def test_check_submissions_passes_the_faculty_ai_model_to_each_job(self):
		set_ai_settings("openai/gpt-5", "sk-test", "anthropic/claude-opus-5-5")
		api.set_my_ai_model("anthropic/claude-opus-5-5")
		self.addCleanup(frappe.db.set_value, "CS17 Profile", self.faculty, "ai_model", None)
		with patch("frappe.enqueue") as enqueue:
			api.check_submissions([self.submission], {})

		self.assertEqual(enqueue.call_args.kwargs["model"], "anthropic/claude-opus-5-5")

	def test_check_submissions_passes_each_job_its_test_results(self):
		test_results = {self.tested_submission: [{"passed": True, "output": "9\n"}]}
		with patch("frappe.enqueue") as enqueue:
			api.check_submissions([self.tested_submission], test_results)

		self.assertTrue(enqueue.call_args.kwargs["test_cases"][0]["passed"])

	def test_save_ai_grade_draft_saves_an_unpublished_grade(self):
		with patch("litellm.completion", return_value=ai_reply('{"marks_obtained": 15, "remarks": "Good"}')):
			api.save_ai_grade_draft(self.submission, [])

		grade = frappe.db.get_value(
			"CS17 Assignment Grade",
			{"submission": self.submission},
			["name", "marks_obtained", "is_published", "published_on"],
			as_dict=True,
		)
		self.addCleanup(frappe.delete_doc, "CS17 Assignment Grade", grade.name, ignore_permissions=True)
		self.assertEqual((grade.marks_obtained, grade.is_published, grade.published_on), (15, 0, None))

	def test_save_ai_grade_draft_keeps_an_existing_grade(self):
		grade = api.grade_submission(self.other_submission, marks_obtained=10)["name"]
		self.addCleanup(frappe.delete_doc, "CS17 Assignment Grade", grade, ignore_permissions=True)

		with patch("litellm.completion", return_value=ai_reply('{"marks_obtained": 15, "remarks": "Good"}')):
			api.save_ai_grade_draft(self.other_submission, [])

		self.assertEqual(frappe.db.get_value("CS17 Assignment Grade", grade, "marks_obtained"), 10)


class TestAISettings(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()

		cls.manager = make_user("manager180@cs17test.com")
		frappe.get_doc("User", cls.manager).add_roles("System Manager")

	def setUp(self):
		self.addCleanup(set_ai_settings, "", "")
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(self.manager)

	def test_save_ai_settings_keeps_the_stored_key_when_left_blank(self):
		api.save_ai_settings("openai/gpt-5", "sk-first")
		api.save_ai_settings("anthropic/claude-opus-5-5")

		self.assertEqual(frappe.get_doc("CS17 AI Settings").get_password("api_key"), "sk-first")

	def test_save_ai_settings_refuses_a_model_without_a_provider(self):
		self.assertRaises(frappe.ValidationError, api.save_ai_settings, ":free", "sk-first")

	def test_save_ai_settings_refuses_another_model_without_a_provider(self):
		self.assertRaises(frappe.ValidationError, api.save_ai_settings, "openai/gpt-5", "sk-first", ":free")

	def test_get_ai_settings_says_a_key_is_stored_without_returning_it(self):
		api.save_ai_settings("openai/gpt-5", "sk-first", "anthropic/claude-opus-5-5")

		self.assertEqual(
			api.get_ai_settings(),
			{"model": "openai/gpt-5", "other_models": "anthropic/claude-opus-5-5", "has_api_key": True},
		)

	def test_get_ai_settings_refuses_a_user_who_is_not_a_system_manager(self):
		frappe.set_user(make_user("faculty181@cs17test.com"))

		self.assertRaises(frappe.PermissionError, api.get_ai_settings)
