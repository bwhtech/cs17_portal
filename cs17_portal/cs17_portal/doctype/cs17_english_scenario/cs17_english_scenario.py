# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CS17EnglishScenario(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		character: DF.Literal["Maya", "Mohsin"]
		enabled: DF.Check
		opening: DF.Data
		story: DF.Text
		story_audio: DF.Attach | None
		task: DF.SmallText
		title: DF.Data
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Scenario"

	def on_update(self):
		if (self.has_value_changed("story") or self.has_value_changed("character")) and frappe.get_cached_doc(
			"CS17 English Settings"
		).elevenlabs_api_key:
			frappe.enqueue(
				"cs17_portal.english_stories.narrate", scenario=self.name, enqueue_after_commit=True
			)
