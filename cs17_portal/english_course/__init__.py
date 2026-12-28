"""The voices and the 30 daily stories that a new site starts with. Desk is where they are changed.

The first four weeks follow the college's English workbook, easiest first. The last two are about work.
Every fifth day is a review.
"""

from cs17_portal.english_course.week_1 import WEEK_1
from cs17_portal.english_course.week_2 import WEEK_2
from cs17_portal.english_course.week_3 import WEEK_3
from cs17_portal.english_course.week_4 import WEEK_4
from cs17_portal.english_course.week_5 import WEEK_5
from cs17_portal.english_course.week_6 import WEEK_6

WEEKS = [WEEK_1, WEEK_2, WEEK_3, WEEK_4, WEEK_5, WEEK_6]

FIRST_VOICES = [
	{"title": "Young woman", "voice_id": "P7vsEyTOpZ6YUTulin8m", "look": "Cat"},
	{"title": "Young man", "voice_id": "iWNf11sz1GrUE4ppxTOL", "look": "Fox"},
	{"title": "Woman", "voice_id": "MwUMLXurEzSN7bIfIdXF", "look": "Elephant"},
	{"title": "Man", "voice_id": "2iAXJEMO2o0PqUHzvZwQ", "look": "Bear"},
]

STORIES = [story for week in WEEKS for story in week]
FIRST_SCENARIOS = [{"lesson": lesson, **story} for lesson, story in enumerate(STORIES, start=1)]
