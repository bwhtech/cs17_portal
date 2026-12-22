# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

import io
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, now_datetime, set_request

from cs17_portal.api import is_assignment_closed
from cs17_portal.cs17_portal.doctype.cs17_assignment_submission.cs17_assignment_submission import (
	edit_submission,
	submit_assignment,
	upload_submission_file,
	validate_submission_value,
)
from cs17_portal.tests.test_api import (
	make_assignment,
	make_cohort,
	make_profile,
	make_submission,
	make_user,
)


class TestDuplicateSubmission(IntegrationTestCase):
	def test_second_submission_for_same_student_and_assignment_is_rejected(self):
		cohort = make_cohort("C29TEST")
		student = make_profile("Student", cohort, make_user("student29@cs17test.com"), "Student 29")
		faculty_user = make_user("faculty29@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 29")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "PDF Task 29", "PDF", 20)
		frappe.set_user("Administrator")

		make_submission(assignment, student, "Student 29", "PDF Task 29")

		self.assertRaises(
			frappe.ValidationError, make_submission, assignment, student, "Student 29", "PDF Task 29"
		)


class TestSubmissionOpenToStudent(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.student_user = make_user("student30@cs17test.com")
		make_profile("Student", make_cohort("C30TEST"), cls.student_user, "Student 30")
		cls.faculty_user = make_user("faculty30@cs17test.com")
		make_profile("Faculty", "C30TEST", cls.faculty_user, "Faculty 30")

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_student_cannot_submit_to_another_cohorts_assignment(self):
		frappe.set_user(self.faculty_user)
		assignment = make_assignment(make_cohort("C31TEST"), "URL Task 31", "URL", 20)

		frappe.set_user(self.student_user)
		self.assertRaises(
			frappe.ValidationError, submit_assignment, assignment, "https://github.com/student/work"
		)

	def test_student_cannot_submit_to_an_unpublished_assignment(self):
		frappe.set_user(self.faculty_user)
		assignment = make_assignment("C30TEST", "URL Task 30", "URL", 20)
		frappe.db.set_value("CS17 Assignment", assignment, "is_published", 0)

		frappe.set_user(self.student_user)
		self.assertRaises(
			frappe.ValidationError, submit_assignment, assignment, "https://github.com/student/work"
		)


class TestSubmissionValueValidation(IntegrationTestCase):
	def _assert_rejected(self, submission_type: str, file_url: str):
		self.assertRaises(frappe.ValidationError, validate_submission_value, submission_type, file_url)

	def test_any_accepts_anything(self):
		validate_submission_value("Any", "/files/anything.exe")
		validate_submission_value(None, "/files/anything.exe")

	def test_pdf_accepts_only_pdf(self):
		validate_submission_value("PDF", "/files/report.pdf")
		self._assert_rejected("PDF", "/files/report.png")

	def test_image_accepts_image_extensions_case_insensitive(self):
		validate_submission_value("Image", "/files/diagram.PNG")
		self._assert_rejected("Image", "/files/notes.pdf")

	def test_zip_accepts_archives(self):
		validate_submission_value("ZIP", "/files/code.tar.gz")
		self._assert_rejected("ZIP", "/files/code.pdf")

	def test_scratch_is_rejected(self):
		self._assert_rejected("Scratch", "/files/game.sb3")

	def test_url_requires_valid_http_url(self):
		validate_submission_value("URL", "https://github.com/student/work")
		self._assert_rejected("URL", "https://")  # no host
		self._assert_rejected("URL", "ftp://example.com/work")
		self._assert_rejected("URL", "/files/work.pdf")


class TestSubmissionFileOwnership(IntegrationTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")

	def test_student_cannot_submit_a_file_they_did_not_upload(self):
		cohort = make_cohort("C32TEST")
		student_user = make_user("student32@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 32")
		faculty_user = make_user("faculty32@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 32")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "PDF Task 32", "PDF", 20)

		frappe.set_user(student_user)
		self.assertRaises(frappe.ValidationError, submit_assignment, assignment, "/private/files/report.pdf")

	def test_file_attached_to_a_submission_needs_a_new_upload_to_submit_again(self):
		cohort = make_cohort("C34TEST")
		student_user = make_user("student34@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 34")
		faculty_user = make_user("faculty34@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 34")

		frappe.set_user(faculty_user)
		first = make_assignment(cohort, "Notes Task 34", "Any", 20)
		second = make_assignment(cohort, "Notes Task 35", "Any", 20)

		frappe.set_user(student_user)
		file = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-34.txt", "is_private": 1, "content": "notes 34"}
		).save(ignore_permissions=True)
		submission = submit_assignment(first, file.file_url)["name"]

		self.assertRaises(frappe.ValidationError, submit_assignment, second, file.file_url)
		self.assertEqual(edit_submission(submission, file.file_url), {"name": submission})

	def test_edit_to_a_new_file_removes_the_old_one(self):
		cohort = make_cohort("C36TEST")
		student_user = make_user("student36@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 36")
		faculty_user = make_user("faculty36@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 36")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "Notes Task 36", "Any", 20)

		frappe.set_user(student_user)
		old = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-36.txt", "is_private": 1, "content": "notes 36"}
		).save(ignore_permissions=True)
		submission = submit_assignment(assignment, old.file_url)["name"]
		new = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": "notes-36-final.txt",
				"is_private": 1,
				"content": "final notes 36",
			}
		).save(ignore_permissions=True)
		edit_submission(submission, new.file_url)

		self.assertEqual(
			frappe.get_all("File", filters={"attached_to_name": submission}, pluck="name"), [new.name]
		)

	def test_edit_with_the_same_file_uploaded_again_leaves_one_file(self):
		cohort = make_cohort("C37TEST")
		student_user = make_user("student37@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 37")
		faculty_user = make_user("faculty37@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 37")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "Notes Task 37", "Any", 20)

		frappe.set_user(student_user)
		file = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-37.txt", "is_private": 1, "content": "notes 37"}
		).save(ignore_permissions=True)
		submission = submit_assignment(assignment, file.file_url)["name"]
		uploaded_again = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-37.txt", "is_private": 1, "content": "notes 37"}
		).save(ignore_permissions=True)
		edit_submission(submission, uploaded_again.file_url)

		self.assertEqual(
			frappe.get_all("File", filters={"file_url": file.file_url}, pluck="name"), [file.name]
		)

	def test_edit_keeps_the_upload_that_was_not_attached(self):
		cohort = make_cohort("C38TEST")
		student_user = make_user("student38@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 38")
		faculty_user = make_user("faculty38@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 38")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "Notes Task 38", "Any", 20)

		frappe.set_user(student_user)
		old = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-38.txt", "is_private": 1, "content": "notes 38"}
		).save(ignore_permissions=True)
		submission = submit_assignment(assignment, old.file_url)["name"]
		new = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": "notes-38-final.txt",
				"is_private": 1,
				"content": "final notes 38",
			}
		).save(ignore_permissions=True)
		with patch("frappe.core.doctype.file.utils.attach_files_to_document"):
			edit_submission(submission, new.file_url)

		self.assertTrue(frappe.db.exists("File", new.name))

	def test_student_cannot_submit_an_upload_under_another_spelling_of_its_url(self):
		cohort = make_cohort("C39TEST")
		student_user = make_user("student39@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 39")
		faculty_user = make_user("faculty39@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 39")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "Notes Task 39", "Any", 20)

		frappe.set_user(student_user)
		file = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-39.txt", "is_private": 1, "content": "notes 39"}
		).save(ignore_permissions=True)

		self.assertRaises(frappe.ValidationError, submit_assignment, assignment, file.file_url.upper())

	def test_edit_cannot_resend_the_attached_file_under_another_spelling_of_its_url(self):
		cohort = make_cohort("C44TEST")
		student_user = make_user("student44@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 44")
		faculty_user = make_user("faculty44@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 44")

		frappe.set_user(faculty_user)
		assignment = make_assignment(cohort, "Notes Task 44", "Any", 20)

		frappe.set_user(student_user)
		file = frappe.get_doc(
			{"doctype": "File", "file_name": "notes-44.txt", "is_private": 1, "content": "notes 44"}
		).save(ignore_permissions=True)
		submission = submit_assignment(assignment, file.file_url)["name"]

		self.assertRaises(frappe.ValidationError, edit_submission, submission, file.file_url.upper())


class TestUploadSubmissionFile(IntegrationTestCase):
	def test_student_uploads_a_zip(self):
		cohort = make_cohort("C480TEST")
		student_user = make_user("student480@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 480")
		assignment = make_assignment(cohort, "ZIP Task 480", "ZIP", 20)
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(student_user)
		self.addCleanup(delattr, frappe.local, "request")
		set_request(method="POST", data={"file": (io.BytesIO(b"PK\x05\x06" + bytes(18)), "work-480.zip")})

		file = upload_submission_file(assignment)

		self.assertEqual((file.owner, file.is_private), (student_user, 1))

	def test_student_uploads_a_webp_image(self):
		cohort = make_cohort("C481TEST")
		student_user = make_user("student481@cs17test.com")
		make_profile("Student", cohort, student_user, "Student 481")
		assignment = make_assignment(cohort, "Image Task 481", "Image", 20)
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(student_user)
		self.addCleanup(delattr, frappe.local, "request")
		set_request(
			method="POST", data={"file": (io.BytesIO(b"RIFF\x04\x00\x00\x00WEBP"), "drawing-481.webp")}
		)

		file = upload_submission_file(assignment)

		self.assertEqual((file.owner, file.is_private), (student_user, 1))

	def test_student_cannot_upload_to_another_cohorts_assignment(self):
		student_user = make_user("student482@cs17test.com")
		make_profile("Student", make_cohort("C482TEST"), student_user, "Student 482")
		assignment = make_assignment(make_cohort("C483TEST"), "Notes Task 483", "Any", 20)
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(student_user)
		self.addCleanup(delattr, frappe.local, "request")
		set_request(method="POST", data={"file": (io.BytesIO(b"notes 482"), "notes-482.txt")})

		self.assertRaises(frappe.ValidationError, upload_submission_file, assignment)


class TestGradePastItsPublishTime(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cohort = make_cohort("C95TEST")
		cls.student_user = make_user("student95@cs17test.com")
		student = make_profile("Student", cohort, cls.student_user, "Student 95")
		faculty_user = make_user("faculty95@cs17test.com")
		make_profile("Faculty", cohort, faculty_user, "Faculty 95")

		frappe.set_user(faculty_user)
		cls.assignment = make_assignment(cohort, "URL Task 95", "URL", 20)
		frappe.set_user("Administrator")

		cls.submission = make_submission(cls.assignment, student, "Student 95", "URL Task 95")
		frappe.get_doc(
			{
				"doctype": "CS17 Assignment Grade",
				"assignment": cls.assignment,
				"submission": cls.submission,
				"marks_obtained": 15,
				"is_published": 0,
				"published_on": add_days(now_datetime(), -1),
			}
		).insert(ignore_permissions=True)

	def setUp(self):
		frappe.set_user(self.student_user)

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_student_cannot_resubmit(self):
		self.assertRaises(
			frappe.ValidationError, edit_submission, self.submission, "https://github.com/student/work"
		)

	def test_assignment_is_closed(self):
		self.assertTrue(is_assignment_closed(self.assignment))


class TestPythonSubmissionCode(IntegrationTestCase):
	def test_code_that_does_not_compile_is_saved(self):
		cohort = make_cohort("C290TEST")
		student = make_profile("Student", cohort, make_user("student290@cs17test.com"), "Student 290")
		assignment = make_assignment(cohort, "Python Task 290", "Python", 20)

		submission = frappe.get_doc(
			{
				"doctype": "CS17 Assignment Submission",
				"assignment": assignment,
				"student": student,
				"code": "def f(:\n",
			}
		).insert(ignore_permissions=True)

		self.assertEqual(
			frappe.db.get_value("CS17 Assignment Submission", submission.name, "code"), "def f(:\n"
		)
