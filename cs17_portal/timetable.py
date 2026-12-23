import json
from datetime import date

import frappe
from frappe import _
from frappe.utils import add_days, add_months, get_time, getdate

from cs17_portal.api import get_current_faculty, require_current_student
from cs17_portal.cs17_portal.doctype.cs17_timetable.cs17_timetable import (
	QUARTERS,
	current_quarter,
	quarter_months,
)

TIMETABLE = "CS17 Timetable"


@frappe.whitelist(methods=["GET"])
def get_my_timetable(quarter: str | None = None) -> dict:
	"""The timetable of the signed-in student's own cohort, for the current quarter by default."""
	cohort = frappe.db.get_value("CS17 Profile", require_current_student(), "cohort")
	return read_timetable(cohort, quarter)


@frappe.whitelist(methods=["GET"])
def get_timetable(cohort: str, quarter: str | None = None) -> dict:
	require_faculty_for_cohort(cohort)
	return read_timetable(cohort, quarter)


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

	name = frappe.db.get_value(TIMETABLE, {"cohort": cohort, "quarter": quarter})
	timetable = (
		frappe.get_doc(TIMETABLE, name, for_update=True)
		if name
		else frappe.new_doc(TIMETABLE, cohort=cohort, quarter=quarter)
	)
	timetable.replace_slots(slots)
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
def save_topics(cohort: str, quarter: str, month: str, topics: dict[str, str] | str) -> None:
	"""Set what is taught in a month. `topics` holds one topic per line for each subject to change."""
	timetable = get_timetable_for_update(cohort, quarter)
	if isinstance(topics, str):
		topics = json.loads(topics)
	if getdate(month) not in quarter_months(cohort, quarter):
		frappe.throw(_("This month is not in {0}.").format(quarter))
	timetable.replace_topics(getdate(month), topics)
	timetable.save(ignore_permissions=True)


def read_timetable(cohort: str | None, quarter: str | None) -> dict:
	if not cohort:
		return {"cohort": None, "quarter": None, "slots": [], "classes": [], "months": []}
	if quarter:
		require_quarter(quarter)
	else:
		quarter = current_quarter(cohort)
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
		"months": read_months(timetable, quarter_months(cohort, quarter), cohort),
	}


def read_months(timetable: "frappe.model.document.Document", months: list[date], cohort: str) -> list[dict]:
	exams = get_exam_dates(cohort, months[0], add_days(add_months(months[-1], 1), -1))
	return [
		{
			"date": str(month),
			"topics": [
				{"subject": row.subject, "topics": row.topics.splitlines()}
				for row in timetable.topics
				if getdate(row.month) == month
			],
			"exams": [exam for exam in exams if exam["date"][:7] == str(month)[:7]],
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
