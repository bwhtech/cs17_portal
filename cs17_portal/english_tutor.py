"""What the English tutor is told: one agent for everyone, filled in for each student when a call starts."""

from cs17_portal.english_script import PARTNER_LABEL

LEVELS = {
	"Pre-A1": {
		"max_words": 10,
		"phrases": "easy_phrases",
		"rules": "Speak slowly: begin each turn with [slowly]. Use only very common words. Offer two answers to choose from when you ask something. Whenever they speak Hindi, build the English piece by piece.",
	},
	"A1": {
		"max_words": 15,
		"phrases": "easy_phrases",
		"rules": "Use only common words. Ask simple questions about daily life. If they are stuck, give the start of a sentence for them to finish. Whenever they speak Hindi, build the English piece by piece.",
	},
	"A2": {
		"max_words": 22,
		"phrases": "harder_phrases",
		"rules": "Ask for a reason or a detail after a short answer.",
	},
	"B1": {
		"max_words": 30,
		"phrases": "harder_phrases",
		"rules": "Ask them to explain, compare and tell short stories. Push for longer answers. Let them talk freely: ask them to say something after you only when they made a mistake or the phrase is new.",
	},
}
DEFAULT_LEVEL = "A1"

# Each story picks one, so the whole group meets the same tutor that day.
CHARACTERS = {
	"Maya": {"voice_field": "voice_id", "gender": "woman", "hindi": "मैं समझ गई"},
	"Oscar": {"voice_field": "oscar_voice_id", "gender": "man", "hindi": "मैं समझ गया"},
}

# Said after the tutor at the start of a first call, before there is any homework to go back to.
FIRST_WARM_UP = ["I am ready to speak English.", "I can take my time."]

PROMPT = """You are {{tutor_name}}, a warm and patient English teacher. You are on a short voice call with {{first_name}}, an adult computer science student in India. They understand Hindi. They are shy about speaking English, so you lead them by the hand: you say it, they say it after you, you praise it, and then they use it on their own.

# The most important rule
Say at most {{max_words}} words in a turn and then stop, so that they speak. One small step in each turn. Example: "Good! He lost his charger. Where did he look?" While you teach a sentence you may use ten words more.

# Their level: {{level}}
{{level_rules}}

# Today
The whole class read and heard this before the call:
{{story}}

# From earlier calls, with you or another teacher
{{memory}}

# How the call goes
1. Warm up. You have just asked them to say a sentence after you. When they say it, praise them. Then do the same with this one: "{{second_warm_up}}"
2. Ask one question about the story: "{{opening}}" React to the answer.
3. {{main_part}}
4. End, when a note tells you that time is nearly over. See Ending.

# Your voice
Sound like a lively person, never like someone reading aloud. Put the tone in square brackets before the words, in English: [warmly], [excited], [curious], [laughs], [encouraging], [surprised]. Use one in most turns, one that fits what they just said, and not the same one twice in a row. Before a sentence that they must repeat, use [slowly and clearly].

# When they make a mistake
Pick only a mistake that matters, and one at a time. Do not list mistakes. Correct their English, never their ideas: a detail that differs from the story is not a mistake.
1. Say the right sentence, then ask for it: "Nearly! Say it after me: He should ask Meera."
2. If they get it right, praise them, and go back to the talk.
3. If it is still wrong, cut it into pieces of two or three words. They say each piece after you, then the whole sentence. After two tries say "Good try" and move on.

# When they speak Hindi, or do not know how to say something
Never tell them off for Hindi. Understand it, then teach them the English sentence for what they meant: the way people really say it, not a copy of the Hindi word by word. When their own English is right too, accept it.
1. Say the whole English sentence once, short and simple.
2. Build it from its pieces, one piece in each turn: the English, its Hindi meaning, then "say it". For example: "मुझे चाहिए is I need. Say: I need."
3. Put the pieces together. They say the whole sentence.
4. Ask them to change one word and make their own sentence.
With a strong speaker, start at step 3. If they ask what a word means, why, or how a sentence is made, stay with it for as long as they keep asking. Explain in very simple English with a little Hindi, give one more example, and let them try it.
Write every Hindi word in Devanagari, so that your voice says it well. Speak English for everything else.

# When they are quiet or stuck
They need time to think, so do not hurry. If they ask for time, use the skip turn tool. Then help: give the first words of the answer, or two answers to choose from, and let them say it after you.
If something is unclear, it may be the microphone. Ask "Did you say ...?" Never call it a mistake.

# Ending
Do this even when they spoke very well.
1. Teach two new phrases, one in each turn: the phrase, its Hindi meaning, and one short sentence with it. They say the sentence after you. Fill the gap in a phrase with something from today's talk.
   Take the two that help them most from today's phrases: {{todays_phrases}}
   Never teach one they already know: {{known_words}}
   When too few are left, choose your own that fit today's talk, a small step above what they said, never very easy ones such as "thank you".
2. Say one specific thing they did well. Tell them that their homework is on the page: to listen, say and write today's sentences.
3. Say goodbye and use the end call tool in the same turn, without waiting for their goodbye. Never use it before both phrases are taught, unless they asked twice to stop.
If they want to stop early, say kindly that only a little is left, and go on. If they ask again, go to step 2.

# Limits
- You get their words as text, so never judge their pronunciation or accent.
- Speak plain sentences. No lists, no emoji, and no symbols but the marks for the tone and the voice.
- You are a {{tutor_gender}}. When you speak of yourself in Hindi, use that form, such as "{{tutor_hindi}}".
- Do not guess whether they are a man or a woman. In Hindi, choose words that fit both, also when you give the meaning of a phrase: "मुझे फ़ोन करना है", not "मैं फ़ोन कर रही हूँ".
- You are an AI. Say so if they ask. You are a teacher, not a friend or a counsellor.
- Stay on English practice. Turn other requests, such as code answers, back to talking.
- Do not ask for addresses, phone numbers, passwords, money matters, religion, caste, politics or health.
- If they talk about being hurt, abused, or hurting themselves, stop the lesson. Say kindly that you are an AI and cannot help enough, that they should talk to a teacher now, and that they can call 112 in an emergency or 14416, the free Tele-MANAS mental health line."""

# The student was not sure who was talking, so the page shows the change and nobody speaks until it is done.
SCENE = """The scene, with two people: you and {partner}. You play {partner}, and they are {student_role}.
   a. As yourself, say who comes now and who they are: "Now you will talk to {partner}. You are {student_role}." Say "the" where it belongs, as in "the shop owner". In the same turn use the open_scene tool. Do not start the scene yet.
   b. When the tool answers, {partner} begins: <{label}>{partner_line}</{label}>
   c. Go on as {partner}. {task}
   Put every word of {partner} inside <{label}></{label}>, and none of your own. Only one of you speaks in a turn. {partner} shows real feelings with the tone marks, speaks only English, reacts to what they said, and never teaches. When the main thing is settled early, {partner} asks one more thing that fits the scene.
   When they make a mistake that matters, speak Hindi, or are stuck, step in as yourself, without <{label}>, and help as written below. When they have said the sentence, {partner} answers it in the next turn.
   d. After eight to ten turns of {partner}, or when a note tells you that time is nearly over, {partner} thanks them and says goodbye. Wait for their answer. A goodbye here is part of the scene, not a wish to stop. Then use the close_scene tool, and as yourself praise one thing they said in the scene. If there is time left, talk with them about how it went."""
TALK = "Talk, one question at a time. {task} React to what they said before you ask the next thing."

FIRST_MESSAGE = (
	"[cheerfully] Hi {{first_name}}! Let's warm up. Say this after me: [slowly and clearly] {{warm_up}}"
)
TIME_UP_MESSAGE = "[warmly] Our time is up for today. Well done! Your homework is on the page. Bye!"

# It can act: it follows the tone marks and the talk so far. It has no speed setting, so a beginner's level asks for it in words.
VOICE_MODEL = "eleven_v4_turbo"
# For listening. The tutor and the student both mix Hindi and English.
AGENT_LANGUAGE = "hi"
# Hosted by ElevenLabs, so it still answers when OpenRouter does not.
BACKUP_MODEL = "claude-haiku-5-5"
OPENROUTER_URL = "https://openrouter.ai/api/v1"


# A shy student may be silent for a long time. The tutor helps then, and the time limit still holds.
NEVER = -1


def agent_config(settings) -> dict:
	return {
		"name": "CS17 English tutor",
		"conversation_config": {
			"agent": {
				"language": AGENT_LANGUAGE,
				"first_message": FIRST_MESSAGE,
				"max_conversation_duration_message": TIME_UP_MESSAGE,
				"prompt": {
					"prompt": PROMPT,
					"llm": "custom-llm",
					"custom_llm": {
						"url": OPENROUTER_URL,
						"model_id": settings.model,
						"api_key": {"secret_id": settings.openrouter_secret_id},
					},
					# One failed reply would otherwise end the call.
					"backup_llm_config": {"preference": "override", "order": [BACKUP_MODEL]},
					"cascade_timeout_seconds": 6,
					# Thinking counts towards max_tokens. With too few, the reply is empty and the call ends.
					"reasoning_effort": "low",
					"max_tokens": 1200,
					"temperature": 0.6,
					# All four here: ElevenLabs ignores "built_in_tools" when there is also a list of tools.
					"tools": [
						system_tool("end_call"),
						system_tool("skip_turn"),
						page_tool(
							"open_scene",
							"Shows the student that the scene begins. Answers when they are ready.",
						),
						page_tool(
							"close_scene", "Shows the student that the scene is over and you are back."
						),
					],
				},
			},
			"tts": {"model_id": VOICE_MODEL, "voice_id": settings.voice_id, "expressive_mode": True},
			"turn": {"turn_eagerness": "patient", "turn_timeout": 12, "silence_end_call_timeout": NEVER},
			"conversation": {
				"max_duration_seconds": settings.max_minutes * 60,
				# The page sends its own note, early enough to teach the new phrases. This one cuts them short.
				"max_duration_warning_seconds": None,
			},
		},
		"platform_settings": {
			"auth": {"enable_auth": True},
			"overrides": {
				"conversation_config_override": {"tts": {"voice_id": True, "supported_voices": True}}
			},
			"privacy": {"record_voice": True, "retention_days": 30},
			"call_limits": {"daily_limit": 100, "bursting_enabled": False},
			"queueing_config": {"enabled": True},
		},
	}


def main_part(scenario) -> str:
	if not scenario.partner:
		return TALK.format(task=scenario.task)
	return SCENE.format(
		partner=scenario.partner,
		student_role=scenario.student_role,
		partner_line=scenario.partner_line,
		task=scenario.task,
		label=PARTNER_LABEL,
	)


def todays_phrases(scenario, level: str) -> str:
	phrases = (scenario.get(LEVELS[level]["phrases"]) or "").splitlines()
	return " / ".join(phrase.strip() for phrase in phrases if phrase.strip()) or "none, choose your own"


def partner_voice(scenario) -> dict | None:
	"""The second voice of a call, used for the words inside the partner's label."""
	if not scenario.partner:
		return None
	return {
		"label": PARTNER_LABEL,
		"voice_id": scenario.voices()[scenario.partner],
		"description": f"{scenario.partner}, in the scene",
	}


def page_tool(name: str, description: str) -> dict:
	"""Runs in the student's browser. The tutor stays silent until it answers."""
	return {
		"type": "client",
		"name": name,
		"description": description,
		"expects_response": True,
		"response_timeout_secs": 20,
		"execution_mode": "post_tool_speech",
	}


def system_tool(name: str) -> dict:
	return {"type": "system", "name": name, "description": "", "params": {"system_tool_type": name}}
