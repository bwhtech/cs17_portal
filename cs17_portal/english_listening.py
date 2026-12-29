"""How close a spoken sentence came to the one the student was asked to say."""

import re
from difflib import SequenceMatcher
from itertools import pairwise

GOOD_MATCH = 0.8
# One word in this many may be missing, because speech recognition mishears too.
WORDS_FOR_EACH_MISS = 6


def compare(sentence: str, heard: str) -> tuple[bool, list[str]]:
	"""Whether the sentence was said well enough, and the words that were not heard."""
	as_written = split_words(sentence)
	wanted = [word.lower() for word in as_written]
	got = follow_spacing([word.lower() for word in split_words(heard)], wanted)
	missing = [word for word in as_written if word.lower() not in got]
	match = SequenceMatcher(None, wanted, got).ratio()
	return match >= GOOD_MATCH and len(missing) <= len(wanted) // WORDS_FOR_EACH_MISS, missing


def follow_spacing(got: list[str], wanted: list[str]) -> list[str]:
	"""Nobody can hear a space: "log into" is "log in to", and "can not" is "cannot"."""
	apart = {first + second: [first, second] for first, second in pairwise(wanted)}
	words = []
	for word in got:
		if words and word not in wanted and words[-1] + word in wanted:
			words[-1] += word
		elif word in wanted:
			words.append(word)
		else:
			words += apart.get(word, [word])
	return words


def split_words(text: str) -> list[str]:
	return re.findall(r"[\w']+", text.replace("\u2019", "'"))
