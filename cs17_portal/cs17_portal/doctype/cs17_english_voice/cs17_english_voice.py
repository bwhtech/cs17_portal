# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CS17EnglishVoice(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		look: DF.Literal["Cat", "Fox", "Elephant", "Bear"]
		title: DF.Data
		voice_id: DF.Data
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Voice"

	def on_update(self):
		if self.is_new() or not self.has_value_changed("voice_id"):
			return
		for story in frappe.get_all(
			"CS17 English Role",
			{"voice": self.name, "parenttype": "CS17 English Scenario"},
			pluck="parent",
			distinct=True,
		):
			frappe.enqueue("cs17_portal.english_stories.narrate", scenario=story, enqueue_after_commit=True)
