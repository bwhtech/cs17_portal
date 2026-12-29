# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

import frappe
import requests
from frappe import _
from frappe.model.document import Document
from frappe.utils import escape_html, to_timedelta

from cs17_portal.elevenlabs import ElevenLabs
from cs17_portal.english_tutor import CHARACTERS, agent_config

AGENT_FIELDS = ("max_minutes", "voice_id", "model", "agent_id", "openrouter_secret_id")


class CS17EnglishSettings(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		agent_id: DF.Data | None
		closes_at: DF.Time
		elevenlabs_api_key: DF.Password | None
		oscar_voice_id: DF.Data
		max_minutes: DF.Int
		model: DF.Data
		openrouter_api_key: DF.Password | None
		openrouter_secret_id: DF.Data | None
		opens_at: DF.Time
		safety_email: DF.Data | None
		voice_id: DF.Data
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Settings"

	def validate(self):
		if not 1 <= self.max_minutes <= 10:
			frappe.throw(_("A call can be 1 to 10 minutes long."))
		if to_timedelta(self.closes_at) <= to_timedelta(self.opens_at):
			frappe.throw(_("The closing time must be after the opening time."))

	def before_save(self):
		if not (self.elevenlabs_api_key and self.openrouter_api_key):
			return
		new_keys = self.has_new_key("elevenlabs_api_key") or self.has_new_key("openrouter_api_key")
		if new_keys or any(self.has_value_changed(field) for field in AGENT_FIELDS):
			self.update_agent()

	def on_update(self):
		if self.elevenlabs_api_key:
			new_voices = [
				name for name, who in CHARACTERS.items() if self.has_value_changed(who["voice_field"])
			]
			frappe.enqueue(
				"cs17_portal.english_stories.narrate_stories",
				queue="long",
				# Saving twice must not pay for every story twice.
				job_id=f"english-stories-{'-'.join(new_voices)}",
				deduplicate=True,
				enqueue_after_commit=True,
				new_voices=new_voices,
			)

	def is_ready(self) -> bool:
		return bool(self.agent_id and self.safety_email)

	def voice_of(self, character: str) -> str:
		return self.get(CHARACTERS[character]["voice_field"])

	def elevenlabs(self) -> ElevenLabs:
		return ElevenLabs(self.get_password("elevenlabs_api_key"))

	def has_new_key(self, field: str) -> bool:
		return not self.is_dummy_password(self.get(field))

	def update_agent(self):
		elevenlabs = self.elevenlabs()
		if self.has_new_key("elevenlabs_api_key"):
			# The stored IDs belong to the account of the old key.
			self.agent_id = self.openrouter_secret_id = None
		is_new_secret = not self.openrouter_secret_id
		try:
			if is_new_secret or self.has_new_key("openrouter_api_key"):
				self.openrouter_secret_id = elevenlabs.save_secret(
					self.openrouter_secret_id, "CS17_OPENROUTER", self.get_password("openrouter_api_key")
				)
			self.agent_id = elevenlabs.save_agent(self.agent_id, agent_config(self))
		except requests.RequestException as error:
			if is_new_secret and self.openrouter_secret_id:
				elevenlabs.delete_secret(self.openrouter_secret_id)
			frappe.throw(_("ElevenLabs did not accept these settings: {0}").format(escape_html(str(error))))
