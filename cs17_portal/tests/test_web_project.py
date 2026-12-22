# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

import base64

import frappe
from frappe.tests import IntegrationTestCase

from cs17_portal import api, gallery, web_project
from cs17_portal.tests.test_api import make_cohort, make_profile, make_user

ROCKET = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n").decode()


class TestWebProject(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()

		cohort = make_cohort("C1180TEST")
		cls.student_user = make_user("student1180@cs17test.com")
		make_profile("Student", cohort, cls.student_user, "Aarav Sharma")
		cls.classmate_user = make_user("student1181@cs17test.com")
		make_profile("Student", cohort, cls.classmate_user, "Diya Patel")
		for user in (cls.student_user, cls.classmate_user):
			frappe.get_doc("User", user).add_roles("CS17 Student")

	def setUp(self):
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(self.student_user)
		self.project = api.create_project("Annual day", project_type="Web")["name"]

	def files_of(self, project: dict) -> dict:
		return {file["path"]: file["content"] for file in project["files"]}

	def test_new_project_has_a_page_and_a_stylesheet(self):
		project = web_project.get_web_project(self.project)

		self.assertEqual(self.files_of(project), {"index.html": "", "style.css": ""})

	def test_save_writes_changed_files_and_keeps_the_rest(self):
		web_project.save_web_project(
			self.project, {"index.html": "<h1>Annual day</h1>", "images/rocket.png": ROCKET}
		)
		web_project.save_web_project(self.project, {"style.css": "h1 { color: teal; }"})

		self.assertEqual(
			self.files_of(web_project.get_web_project(self.project)),
			{
				"index.html": "<h1>Annual day</h1>",
				"style.css": "h1 { color: teal; }",
				"images/rocket.png": ROCKET,
			},
		)

	def test_file_saved_without_content_is_deleted(self):
		web_project.save_web_project(self.project, {"style.css": None})

		self.assertEqual(self.files_of(web_project.get_web_project(self.project)), {"index.html": ""})

	def test_other_files_and_paths_outside_the_project_are_refused(self):
		for path in ("game.js", "../index.html", "/index.html", "images//rocket.png"):
			with self.subTest(path=path):
				self.assertRaisesRegex(
					frappe.ValidationError,
					"cannot be added",
					web_project.save_web_project,
					self.project,
					{path: ""},
				)

	def test_classmate_cannot_open_a_project_that_is_not_shared(self):
		frappe.set_user(self.classmate_user)

		self.assertRaises(frappe.PermissionError, web_project.get_web_project, self.project)

	def test_classmate_copies_a_shared_project_with_its_files(self):
		web_project.save_web_project(self.project, {"index.html": "<h1>Annual day</h1>"})
		gallery.share_project(self.project)

		frappe.set_user(self.classmate_user)
		copy = gallery.copy_shared_project(self.project)["name"]

		self.assertEqual(
			self.files_of(web_project.get_web_project(copy))["index.html"], "<h1>Annual day</h1>"
		)
		self.assertEqual(
			self.files_of(gallery.get_shared_project(self.project))["index.html"], "<h1>Annual day</h1>"
		)
