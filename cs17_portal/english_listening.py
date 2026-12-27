"""How close a spoken sentence came to the one the student was asked to say."""

import re
from difflib import SequenceMatcher

GOOD_MATCH = 0.8
# One word in this many may be missing, because speech recognition mishears too.
WORDS_FOR_EACH_MISS = 6


def compare(sentence: str, heard: str) -> tuple[bool, list[str]]:
	"""Whether the sentence was said well enough, and the words that were not heard."""
	wanted, got = split_words(sentence), split_words(heard)
	missing = [word for word in wanted if word not in got]
	match = SequenceMatcher(None, wanted, got).ratio()
	return match >= GOOD_MATCH and len(missing) <= len(wanted) // WORDS_FOR_EACH_MISS, missing


def split_words(text: str) -> list[str]:
	return re.findall(r"[\w']+", text.lower().replace("\u2019", "'"))
