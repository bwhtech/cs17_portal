# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase

from cs17_portal.install import allow_submission_files, remove_helpdesk_home_pages


class TestInstall(IntegrationTestCase):
	def test_adds_submission_file_types_to_a_restricted_extension_list(self):
		frappe.db.set_single_value("System Settings", "allowed_file_extensions", "PDF\nPNG\nZIP")

		allow_submission_files()

		self.assertEqual(
			frappe.db.get_single_value("System Settings", "allowed_file_extensions"),
			"PDF\nPNG\nZIP\nSB3\nGZ\nTGZ\nGIF\nWEBP\nWEBM\nOGG\nM4A\nMP3",
		)

	def test_helpdesk_is_no_longer_the_portal_home_page(self):
		frappe.db.set_single_value("Portal Settings", "default_portal_home", "/helpdesk")

		remove_helpdesk_home_pages()

		self.assertFalse(frappe.db.get_singles_dict("Portal Settings").default_portal_home)
