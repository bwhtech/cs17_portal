"""The scenarios and stories the whole group shares, one a day."""

import frappe
import requests
from frappe import _
from frappe.query_builder.functions import Max
from frappe.utils import nowdate

from cs17_portal.english_course import FIRST_SCENARIOS, FIRST_VOICES
from cs17_portal.english_script import split_story

SCENARIO = "CS17 English Scenario"
VOICE = "CS17 English Voice"
CALL = "CS17 English Call"
# This model has no speed setting, and the group is learning English.
PACE = "[speaking slowly]"


def add_first_scenarios() -> None:
	for doctype, records in ((VOICE, FIRST_VOICES), (SCENARIO, FIRST_SCENARIOS)):
		for record in records:
			if not frappe.db.exists(doctype, record["title"]):
				frappe.get_doc({"doctype": doctype, **record}).insert(ignore_permissions=True)


def get_todays_scenario() -> "frappe.model.document.Document | None":
	"""The one the group already started today, or else a new one, or else the one it used longest ago."""
	started = frappe.db.get_value(
		CALL,
		{"started_at": [">=", nowdate()], "scenario": ["is", "set"]},
		"scenario",
		order_by="started_at asc",
	)
	name = started or least_recent_scenario()
	return frappe.get_doc(SCENARIO, name) if name else None


def least_recent_scenario() -> str | None:
	scenario = frappe.qb.DocType(SCENARIO)
	call = frappe.qb.DocType(CALL)
	# MariaDB sorts NULL first, so a scenario nobody has used comes before the rest.
	rows = (
		frappe.qb.from_(scenario)
		.left_join(call)
		.on(call.scenario == scenario.name)
		.select(scenario.name)
		.where(scenario.enabled == 1)
		.groupby(scenario.name)
		.orderby(Max(call.started_at))
		.orderby(scenario.lesson)
		.orderby(scenario.creation)
		.limit(1)
		.run()
	)
	return rows[0][0] if rows else None


def narrate_stories(new_voices: list[str] | None = None) -> None:
	"""Stories without audio, and all those told by a character whose voice has changed."""
	missing = {"story_audio": ["is", "not set"], "character": ["in", new_voices or [""]]}
	for name in frappe.get_all(SCENARIO, or_filters=missing, pluck="name", order_by="lesson asc"):
		try:
			narrate(name)
		except requests.RequestException:
			# The next save of the settings tries this one again.
			frappe.log_error(title=_("The story {0} was not read out").format(name))
		# nosemgrep: frappe-manual-commit -- a job of many minutes must keep the stories it has made
		frappe.db.commit()


def narrate(scenario: str) -> None:
	settings = frappe.get_cached_doc("CS17 English Settings")
	doc = frappe.get_doc(SCENARIO, scenario)
	tutor, voices = settings.voice_of(doc.character), doc.voices()
	audio = settings.elevenlabs().speak_together(
		[
			{"text": f"{PACE} {line['text']}", "voice_id": voices[line["role"]] if line["role"] else tutor}
			for line in split_story(doc.story)
		]
	)
	old_files = frappe.get_all(
		"File",
		filters={
			"attached_to_doctype": SCENARIO,
			"attached_to_name": doc.name,
			"attached_to_field": "story_audio",
		},
		pluck="name",
	)
	doc.db_set("story_audio", attach_audio(doc, f"story-{frappe.scrub(doc.title)}.mp3", audio, "story_audio"))
	# Only now: Frappe refuses to delete a file that a field still points to.
	for old_file in old_files:
		frappe.delete_doc("File", old_file, ignore_permissions=True)


def attach_audio(doc, file_name: str, audio: bytes, field: str | None = None) -> str:
	file = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": file_name,
			"is_private": 1,
			"content": audio,
			"attached_to_doctype": doc.doctype,
			"attached_to_name": doc.name,
			"attached_to_field": field,
		}
	).insert(ignore_permissions=True)
	return file.file_url
