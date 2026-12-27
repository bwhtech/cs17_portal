"""The scenarios and stories the whole group shares, one a day."""

import frappe
from frappe.query_builder.functions import Max
from frappe.utils import nowdate

from cs17_portal.english_tutor import VOICE_MODEL

SCENARIO = "CS17 English Scenario"
CALL = "CS17 English Call"
STORY_SPEED = 0.85

FIRST_SCENARIOS = [
	{
		"title": "The lost charger",
		"story": "Ravi has an exam at ten o'clock. He opens his bag. His laptop charger is not there! His battery is at five percent. He looks under the bed. He looks on the table. Then he sees his friend Meera. She has a charger in her hand. Ravi smiles, but the charger is not his. What should he do?",
		"opening": "Did you like the story? What did Ravi lose?",
		"task": "Ask about the story, one small question at a time. Then ask what Ravi should say to Meera, and act it out: you are Meera.",
	},
	{
		"title": "Asking for help",
		"story": "You are in the computer lab. Your program does not run. You do not understand the error. Your classmate sits next to you and she is good at Python. You want her help, but she is busy. You need to ask in a nice way, say what the problem is, and thank her.",
		"opening": "I am your classmate, and I am typing. What do you say to me?",
		"task": "Play the busy but kind classmate. Ask what the problem is. After they thank you, swap: you ask them for help.",
	},
	{
		"title": "The first stand-up",
		"story": "It is Anita's first day in a software team. Every morning the team stands in a circle. Each person answers three questions. What did you do yesterday? What will you do today? Is anything stopping you? Anita is nervous. She says, 'Yesterday I set up my laptop. Today I will read the code. I cannot log in to one tool.' Her team says, 'Great, we can help you!'",
		"opening": "Now it is your turn. What did you do yesterday?",
		"task": "Run a stand-up with them: yesterday, today, and what is stopping them. Listen for past and future tense. Ask one follow-up question for each answer.",
	},
	{
		"title": "The broken app",
		"character": "Mohsin",
		"story": "A shop owner uses an app to take orders. This morning the app does not open. Customers are waiting. The shop owner calls the support team and is a little angry. You work in the support team. You must stay calm, ask good questions, find the problem and say what you will do next.",
		"opening": "Hello, support? Your app is not opening, and I have customers waiting!",
		"task": "Play the worried shop owner. Your phone was updated last night, but say so only when asked what changed. Calm down when they are polite.",
	},
	{
		"title": "The two job offers",
		"story": "Imran has two job offers. The first job is in his home town. The pay is low, but he can live with his family. The second job is in Bengaluru. The pay is high, but he does not know anyone there. He must answer today. His mother says, 'Stay here.' His friend says, 'Go!'",
		"opening": "Which job should Imran take, and why?",
		"task": "Ask for their choice and one reason. Then gently take the other side, so that they must explain more.",
	},
]


def add_first_scenarios() -> None:
	for scenario in FIRST_SCENARIOS:
		if not frappe.db.exists(SCENARIO, scenario["title"]):
			frappe.get_doc({"doctype": SCENARIO, **scenario}).insert(ignore_permissions=True)


def get_todays_scenario() -> "frappe._dict | None":
	"""The one the group already started today, or else the one it used longest ago."""
	started = frappe.db.get_value(
		CALL,
		{"started_at": [">=", nowdate()], "scenario": ["is", "set"]},
		"scenario",
		order_by="started_at asc",
	)
	name = started or least_recent_scenario()
	if not name:
		return None
	return frappe.db.get_value(
		SCENARIO,
		name,
		["name", "title", "character", "story", "story_audio", "opening", "task"],
		as_dict=True,
	)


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
		.orderby(scenario.creation)
		.limit(1)
		.run()
	)
	return rows[0][0] if rows else None


def narrate_stories(new_voices: list[str] | None = None) -> None:
	"""Stories without audio, and all those told by a character whose voice has changed."""
	missing = {"story_audio": ["is", "not set"], "character": ["in", new_voices or [""]]}
	for name in frappe.get_all(SCENARIO, or_filters=missing, pluck="name"):
		narrate(name)


def narrate(scenario: str) -> None:
	settings = frappe.get_cached_doc("CS17 English Settings")
	doc = frappe.get_doc(SCENARIO, scenario)
	audio = settings.elevenlabs().speak(doc.story, settings.voice_of(doc.character), VOICE_MODEL, STORY_SPEED)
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
