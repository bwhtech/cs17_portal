import json
from datetime import date

import frappe
from frappe import _
from frappe.utils import format_date, get_first_day, get_last_day, get_time, getdate

from cs17_portal.api import get_current_faculty, require_current_student
from cs17_portal.cs17_portal.doctype.cs17_cohort.cs17_cohort import QUARTERS

TIMETABLE = "CS17 Timetable"


@frappe.whitelist(methods=["GET"])
def get_my_timetable(quarter: str | None = None) -> dict:
	"""The timetable of the signed-in student's own cohort, for the current quarter by default."""
	cohort = frappe.db.get_value("CS17 Profile", require_current_student(), "cohort")
	return read_timetable(cohort, quarter)


@frappe.whitelist(methods=["GET"])
def get_timetable(cohort: str, quarter: str | None = None) -> dict:
	require_faculty_for_cohort(cohort)
	timetable = read_timetable(cohort, quarter)
	return {**timetable, "copy_from": [] if timetable["classes"] else quarters_with_classes(cohort)}


@frappe.whitelist(methods=["POST"])
def save_class_times(cohort: str, quarter: str, slots: list | str) -> None:
	require_faculty_for_cohort(cohort)
	require_quarter(quarter)
	if isinstance(slots, str):
		slots = json.loads(slots)
	if not slots:
		frappe.throw(_("Add at least one class time."))
	if any(not slot.get("start_time") or not slot.get("end_time") for slot in slots):
		frappe.throw(_("Every class time needs a start and an end."))

	timetable = get_or_new_timetable(cohort, quarter)
	timetable.replace_slots(slots)
	timetable.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def copy_quarter(cohort: str, quarter: str, source: str) -> None:
	"""Fill a quarter that has no classes with the class times and classes of `source`."""
	require_faculty_for_cohort(cohort)
	require_quarter(quarter)
	if source not in quarters_with_classes(cohort):
		frappe.throw(_("{0} has no classes to copy.").format(source))
	timetable = get_or_new_timetable(cohort, quarter)
	if timetable.classes:
		frappe.throw(_("{0} already has classes.").format(quarter))
	timetable.copy_week(frappe.get_doc(TIMETABLE, {"cohort": cohort, "quarter": source}))
	timetable.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def save_class(
	cohort: str,
	quarter: str,
	day: str,
	start_time: str,
	end_time: str,
	subject: str,
	sub_heading: str = "",
	teacher: str | None = None,
	class_name: str | None = None,
) -> None:
	"""Add a class, or change the one named `class_name`."""
	timetable = get_timetable_for_update(cohort, quarter)
	if not subject.strip():
		frappe.throw(_("Enter a subject."))
	row = get_class_row(timetable, class_name) if class_name else timetable.append("classes", {})
	if teacher and teacher != row.teacher:
		require_teacher_of_cohort(teacher, cohort)
	row.update(
		{
			"day": day,
			"start_time": start_time,
			"end_time": end_time,
			"subject": subject.strip(),
			"sub_heading": sub_heading.strip(),
			"teacher": teacher or None,
		}
	)
	timetable.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def delete_class(cohort: str, quarter: str, class_name: str) -> None:
	timetable = get_timetable_for_update(cohort, quarter)
	timetable.remove(get_class_row(timetable, class_name))
	timetable.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def clear_classes(cohort: str, quarter: str) -> None:
	"""Delete every class of a quarter. Its class times stay."""
	timetable = get_timetable_for_update(cohort, quarter)
	timetable.set("classes", [])
	timetable.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def save_topics(cohort: str, month: str, topics: dict[str, str] | str) -> None:
	"""Set what is taught in a month. `topics` holds one topic per line for each subject to change."""
	doc = get_cohort_for_update(cohort)
	if isinstance(topics, str):
		topics = json.loads(topics)
	if getdate(month) not in doc.months():
		frappe.throw(_("This month is not in any quarter of {0}.").format(cohort))
	doc.replace_topics(getdate(month), topics)
	doc.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def save_holidays(
	cohort: str, month: str, holidays: list | str, parents_days: list[str] | str | None = None
) -> None:
	"""Set the holidays of a month, each with a `date`, a `title` and an `end_date` if it is longer
	than a day. `parents_days` are dates; without it they stay as they are."""
	doc = get_cohort_for_update(cohort)
	if isinstance(holidays, str):
		holidays = json.loads(holidays)
	if isinstance(parents_days, str):
		parents_days = json.loads(parents_days)
	first = get_first_day(month)
	rows = [
		{
			"date": row.get("date"),
			"end_date": row.get("end_date") or None,
			"title": (row.get("title") or "").strip(),
		}
		for row in holidays
	]
	if any(not row["date"] or not row["title"] for row in rows):
		frappe.throw(_("Every holiday needs a name and a date."))
	if any(
		getdate(row["date"]) > get_last_day(first) or getdate(row["end_date"] or row["date"]) < first
		for row in rows
	):
		frappe.throw(_("Every holiday must be in {0}.").format(format_date(first, "MMMM yyyy")))
	if any(not day or get_first_day(day) != first for day in parents_days or []):
		frappe.throw(_("Every Parents' Day must be in {0}.").format(format_date(first, "MMMM yyyy")))
	doc.replace_holidays(first, rows)
	if parents_days is not None:
		doc.replace_parents_days(first, {getdate(day) for day in parents_days})
	doc.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def save_breaks(cohort: str, months: list[str] | str) -> None:
	"""Set the months that do not count. The topics of a break month stay, in case it counts again."""
	doc = get_cohort_for_update(cohort)
	if isinstance(months, str):
		months = json.loads(months)
	breaks = sorted({get_first_day(month) for month in months if month})
	if breaks and breaks[0] < get_first_day(doc.start_date):
		frappe.throw(_("A break cannot be before the cohort starts."))
	for month in breaks:
		# The page shows no break months, so the exam would be on no page.
		if month not in doc.breaks() and get_exam_dates(cohort, month, get_last_day(month)):
			frappe.throw(
				_("{0} has exams. Move them to another month first.").format(format_date(month, "MMMM yyyy"))
			)
	doc.set("break_months", [{"month": month} for month in breaks])
	doc.save(ignore_permissions=True)


def quarters_with_classes(cohort: str) -> list[str]:
	timetables = frappe.get_all(TIMETABLE, filters={"cohort": cohort}, fields=["name", "quarter"])
	filled = frappe.get_all(
		"CS17 Timetable Class",
		filters={"parent": ("in", [row.name for row in timetables]), "parenttype": TIMETABLE},
		pluck="parent",
		distinct=True,
		order_by=None,
	)
	return sorted(row.quarter for row in timetables if row.name in filled)


def get_or_new_timetable(cohort: str, quarter: str) -> "frappe.model.document.Document":
	name = frappe.db.get_value(TIMETABLE, {"cohort": cohort, "quarter": quarter})
	if name:
		return frappe.get_doc(TIMETABLE, name, for_update=True)
	return frappe.new_doc(TIMETABLE, cohort=cohort, quarter=quarter)


def read_timetable(cohort: str | None, quarter: str | None) -> dict:
	if not cohort:
		return {
			"cohort": None,
			"quarter": None,
			"slots": [],
			"classes": [],
			"months": [],
			"starts_on": None,
			"breaks": [],
		}
	doc = frappe.get_doc("CS17 Cohort", cohort)
	if quarter:
		require_quarter(quarter)
	else:
		quarter = doc.current_quarter()
	name = frappe.db.get_value(TIMETABLE, {"cohort": cohort, "quarter": quarter})
	timetable = frappe.get_doc(TIMETABLE, name) if name else frappe.new_doc(TIMETABLE)
	teachers = get_teachers([row.teacher for row in timetable.classes if row.teacher])
	return {
		"cohort": cohort,
		"quarter": quarter,
		"slots": [{"name": slot.name, **times(slot)} for slot in timetable.slots],
		"classes": [
			{
				"name": row.name,
				"day": row.day,
				**times(row),
				"subject": row.subject,
				"sub_heading": row.sub_heading,
				"teacher": teachers.get(row.teacher),
			}
			for row in timetable.classes
		],
		"months": read_months(doc, quarter),
		"starts_on": str(get_first_day(doc.start_date)),
		"breaks": sorted(str(month) for month in doc.breaks()),
	}


def read_months(cohort: "frappe.model.document.Document", quarter: str) -> list[dict]:
	months = cohort.quarter_months(quarter)
	exams = get_exam_dates(cohort.name, months[0], get_last_day(months[-1]))
	return [
		{
			"date": str(month),
			"topics": [
				{"subject": row.subject, "topics": row.topics.splitlines()}
				for row in cohort.topics
				if getdate(row.month) == month
			],
			"exams": [exam for exam in exams if exam["date"][:7] == str(month)[:7]],
			"holidays": [
				{
					"name": row.name,
					"title": row.title,
					"date": str(row.date),
					"end_date": str(row.end_date) if row.end_date else None,
				}
				for row in cohort.holidays_in(month)
			],
			"parents_days": [str(day) for day in cohort.parents_days_in(month)],
		}
		for month in months
	]


def get_exam_dates(cohort: str, start: date, end: date) -> list[dict]:
	dates = [*get_written_exam_dates(cohort), *get_coding_exam_dates(cohort)]
	return sorted(
		(exam for exam in dates if start <= getdate(exam["date"]) <= end),
		key=lambda exam: (exam["date"], exam["title"]),
	)


def get_written_exam_dates(cohort: str) -> list[dict]:
	"""One entry for each subject with its own date, or one for the whole exam when none has."""
	exams = frappe.get_all(
		"CS17 Exam", filters={"cohort": cohort}, fields=["name", "exam_name", "start_date", "end_date"]
	)
	subjects = frappe.get_all(
		"CS17 Exam Subject",
		filters={
			"parent": ("in", [exam.name for exam in exams]),
			"parenttype": "CS17 Exam",
			"exam_date": ("is", "set"),
		},
		fields=["name", "parent", "subject_name", "exam_date"],
	)
	dates = [
		{
			"name": row.name,
			"title": next(exam.exam_name for exam in exams if exam.name == row.parent),
			"subject": row.subject_name,
			"date": str(row.exam_date),
			"end_date": None,
		}
		for row in subjects
	]
	dated = {row.parent for row in subjects}
	return dates + [
		{
			"name": exam.name,
			"title": exam.exam_name,
			"subject": None,
			"date": str(exam.start_date),
			"end_date": str(exam.end_date) if exam.end_date and exam.end_date != exam.start_date else None,
		}
		for exam in exams
		if exam.start_date and exam.name not in dated
	]


def get_coding_exam_dates(cohort: str) -> list[dict]:
	return [
		{
			"name": exam.name,
			"title": exam.title,
			"subject": None,
			"date": str(getdate(exam.opens_on)),
			"end_date": None,
		}
		for exam in frappe.get_all(
			"CS17 Coding Exam",
			filters={"cohort": cohort, "is_published": 1},
			fields=["name", "title", "opens_on"],
		)
	]


def times(row: "frappe.model.document.Document") -> dict:
	return {field: get_time(row.get(field)).strftime("%H:%M") for field in ("start_time", "end_time")}


def get_teachers(users: list[str]) -> dict[str, dict]:
	if not users:
		return {}
	profiles = frappe.get_all(
		"CS17 Profile",
		filters={"user": ("in", users), "profile_type": "Faculty"},
		fields=["user", "full_name", "profile_picture"],
	)
	return {profile.user: profile for profile in profiles}


def get_timetable_for_update(cohort: str, quarter: str) -> "frappe.model.document.Document":
	require_faculty_for_cohort(cohort)
	name = frappe.db.get_value(TIMETABLE, {"cohort": cohort, "quarter": quarter})
	if not name:
		frappe.throw(_("Set the class times first."))
	# Two faculty can edit at once: each save must start from the other's result.
	return frappe.get_doc(TIMETABLE, name, for_update=True)


def get_cohort_for_update(cohort: str) -> "frappe.model.document.Document":
	require_faculty_for_cohort(cohort)
	return frappe.get_doc("CS17 Cohort", cohort, for_update=True)


def get_class_row(
	timetable: "frappe.model.document.Document", class_name: str
) -> "frappe.model.document.Document":
	row = next((row for row in timetable.classes if row.name == class_name), None)
	if not row:
		frappe.throw(_("This class is no longer in the timetable."), frappe.DoesNotExistError)
	return row


def require_quarter(quarter: str) -> None:
	if quarter not in QUARTERS:
		frappe.throw(_("Choose a quarter from Q1 to Q6."))


def require_faculty_for_cohort(cohort: str) -> None:
	faculty = get_current_faculty()
	if faculty.cohort and faculty.cohort != cohort:
		frappe.throw(_("Not permitted"), frappe.PermissionError)


def require_teacher_of_cohort(user: str, cohort: str) -> None:
	teacher = frappe.db.get_value(
		"CS17 Profile", {"user": user, "profile_type": "Faculty"}, "cohort", as_dict=True
	)
	if not teacher or (teacher.cohort and teacher.cohort != cohort):
		frappe.throw(_("The teacher must be a faculty member of this cohort."))
