# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from cs17_portal.english_script import split_story


class CS17EnglishScenario(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from cs17_portal.cs17_portal.doctype.cs17_english_role.cs17_english_role import CS17EnglishRole

		character: DF.Literal["Maya", "Oscar"]
		enabled: DF.Check
		opening: DF.Data
		partner: DF.Data | None
		partner_line: DF.SmallText | None
		roles: DF.Table[CS17EnglishRole]
		story: DF.Text
		story_audio: DF.Attach | None
		student_role: DF.Data | None
		task: DF.SmallText
		title: DF.Data
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Scenario"

	def before_save(self):
		# A story without a number would come before lesson 1.
		if not self.lesson:
			last = frappe.get_all(self._DOCTYPE_NAME, fields=[{"MAX": "lesson", "as": "lesson"}])[0].lesson
			self.lesson = (last or 0) + 1

	def validate(self):
		people = {row.role for row in self.roles}
		speakers = {line["role"] for line in split_story(self.story) if line["role"]}
		if missing := speakers - people:
			frappe.throw(
				_("Add these to the people in the story, with a voice: {0}").format(
					", ".join(sorted(missing))
				)
			)
		if self.partner and self.partner not in people:
			frappe.throw(_("The student can only talk to one of the people in the story."))

	def on_update(self):
		if self.sounds_different() and frappe.get_cached_doc("CS17 English Settings").elevenlabs_api_key:
			frappe.enqueue(
				"cs17_portal.english_stories.narrate", scenario=self.name, enqueue_after_commit=True
			)

	def sounds_different(self) -> bool:
		before = self.get_doc_before_save()
		return not before or any(
			getter(before) != getter(self)
			for getter in (
				lambda doc: doc.story,
				lambda doc: doc.character,
				lambda doc: {row.role: row.voice for row in doc.roles},
			)
		)

	def voices(self) -> dict[str, str]:
		"""The ElevenLabs voice of each person in the story."""
		return {
			row.role: frappe.get_cached_value("CS17 English Voice", row.voice, "voice_id")
			for row in self.roles
		}
