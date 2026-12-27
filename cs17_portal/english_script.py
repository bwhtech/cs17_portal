"""How a story is written down: who says each line, and in which tone."""

import re

TONE = re.compile(r"\[[^\[\]]+\]\s*")
# In a call the tutor puts this around the words of the person they play.
PARTNER_LABEL = "Partner"
PARTNER_WORDS = re.compile(rf"<{PARTNER_LABEL}>(.*?)(?:</{PARTNER_LABEL}>|$)", re.DOTALL)
LINE_OF_A_PERSON = re.compile(r"^([^:\[\].!?]{1,60}):\s+(.+)$")


def split_story(story: str) -> list[dict]:
	"""The lines in order. The tutor tells those without a role."""
	lines = []
	for text in [line.strip() for line in story.splitlines() if line.strip()]:
		person = LINE_OF_A_PERSON.match(text)
		lines.append(
			{"role": person[1].strip(), "text": person[2]} if person else {"role": None, "text": text}
		)
	return lines


def split_turn(message: str) -> list[dict]:
	"""What the tutor said in one turn, as themselves and as the partner."""
	parts = PARTNER_WORDS.split(message)
	turns = [{"is_partner": bool(index % 2), "text": without_tone(part)} for index, part in enumerate(parts)]
	return [turn for turn in turns if turn["text"]]


def without_tone(text: str) -> str:
	return TONE.sub("", text).strip()
