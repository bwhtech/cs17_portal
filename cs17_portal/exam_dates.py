import json

import frappe
from frappe import _
from frappe.utils import format_date, get_datetime, get_first_day

from cs17_portal.cs17_portal.doctype.cs17_grading_scale.cs17_grading_scale import get_default_scale
from cs17_portal.timetable import get_cohort_for_update, require_faculty_for_cohort, require_quarter


@frappe.whitelist(methods=["GET"])
def get_exams(cohort: str) -> dict:
	"""The written exams of a cohort with their subjects, and every subject to choose from."""
	require_faculty_for_cohort(cohort)
	exams = frappe.get_all(
		"CS17 Exam",
		filters={"cohort": cohort},
		fields=["name", "exam_name", "quarter", "start_date", "modified"],
		order_by="start_date desc, creation desc",
	)
	rows = frappe.get_all(
		"CS17 Exam Subject",
		filters={"parent": ("in", [exam.name for exam in exams]), "parenttype": "CS17 Exam"},
		fields=["parent", "subject", "exam_date"],
		order_by="idx asc",
	)
	used = {row.subject for row in rows}
	return {
		"exams": [
			{
				"name": exam.name,
				"title": exam.exam_name,
				"quarter": exam.quarter,
				"start_date": exam.start_date and str(exam.start_date),
				"modified": str(exam.modified),
				"subjects": [
					{"subject": row.subject, "date": str(row.exam_date or "")}
					for row in rows
					if row.parent == exam.name
				],
			}
			for exam in exams
		],
		# An inactive subject stays in the list for the exams that already have it.
		"subjects": [
			{"name": subject.name, "title": subject.subject_name}
			for subject in frappe.get_all(
				"CS17 Subject", fields=["name", "subject_name", "is_active"], order_by="subject_name asc"
			)
			if subject.is_active or subject.name in used
		],
	}


@frappe.whitelist(methods=["POST"])
def save_exam(cohort: str, exam: str, month: str, modified: str, subjects: list | str) -> None:
	"""Set the subjects of an exam that have a date in `month`. The dates in other months stay."""
	require_faculty_for_cohort(cohort)
	if frappe.db.get_value("CS17 Exam", exam, "cohort") != cohort:
		frappe.throw(_("This exam is not in {0}.").format(cohort), frappe.DoesNotExistError)
	subjects = read_subjects(subjects, month)
	first = get_first_day(month)
	if subjects and first in frappe.get_doc("CS17 Cohort", cohort).breaks():
		frappe.throw(_("{0} is a break month.").format(format_date(first, "MMMM yyyy")))

	doc = frappe.get_doc("CS17 Exam", exam, for_update=True)
	# The rows replace the saved ones, so they must not come from an older copy.
	if get_datetime(doc.modified) != get_datetime(modified):
		frappe.throw(_("Someone else changed this exam. Close this and open it again."))
	doc.replace_dates(first, subjects)
	doc.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def create_exam(cohort: str, quarter: str, month: str, subjects: list | str) -> None:
	"""Create the exam of a quarter that has none, with the subjects that have a date in `month`."""
	# The lock on the cohort keeps two faculty from both creating it.
	doc = get_cohort_for_update(cohort)
	require_quarter(quarter)
	if get_first_day(month) not in doc.quarter_months(quarter):
		frappe.throw(_("{0} is not in {1}.").format(format_date(month, "MMMM yyyy"), quarter))
	subjects = read_subjects(subjects, month)
	if any(exam_is_of_quarter(exam, quarter) for exam in get_exams(cohort)["exams"]):
		frappe.throw(_("{0} already has an exam. Close this and open it again.").format(quarter))
	scale = get_default_scale() or frappe.db.get_value(
		"CS17 Exam", {"cohort": cohort}, "grading_scale", order_by="creation desc"
	)
	if not scale:
		frappe.throw(_("Set a default grading scale in Desk first."))

	exam = frappe.new_doc("CS17 Exam", cohort=cohort, exam_name=quarter, grading_scale=scale)
	exam.quarter = frappe.db.exists("CS17 Quarter", quarter)
	exam.replace_dates(get_first_day(month), subjects)
	exam.insert(ignore_permissions=True)


def exam_is_of_quarter(exam: dict, quarter: str) -> bool:
	"""An exam made in Desk may have the quarter only in its name."""
	return quarter in (exam["quarter"], exam["title"])


def read_subjects(subjects: list | str, month: str) -> list[dict]:
	"""The `subject` and `date` of each row, checked to be in `month`."""
	if isinstance(subjects, str):
		subjects = json.loads(subjects)
	if any(not row.get("subject") or not row.get("date") for row in subjects):
		frappe.throw(_("Every exam needs a subject and a date."))
	if len({row["subject"] for row in subjects}) < len(subjects):
		frappe.throw(_("A subject is listed more than once."))
	first = get_first_day(month)
	if any(get_first_day(row["date"]) != first for row in subjects):
		frappe.throw(_("Every exam must be in {0}.").format(format_date(first, "MMMM yyyy")))
	return subjects
