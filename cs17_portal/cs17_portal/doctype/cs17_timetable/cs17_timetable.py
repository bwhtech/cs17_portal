# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

from datetime import date
from itertools import pairwise

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, format_time, get_first_day, get_time, getdate

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
QUARTERS = ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6")
MONTHS_IN_QUARTER = 3


class CS17Timetable(Document):
	def validate(self):
		self.validate_rows()
		self.sort_rows()
		self.validate_slots()
		self.validate_classes()

	def replace_slots(self, slots: list[dict]) -> None:
		"""Set the class times. Classes move with their time, and go when all their times are removed."""
		kept = {slot.get("name"): slot for slot in slots if slot.get("name")}
		classes = []
		for row in self.classes:
			times = [kept[slot.name] for slot in self.slots_of(row) if slot.name in kept]
			if times:
				row.start_time = min((slot["start_time"] for slot in times), key=get_time)
				row.end_time = max((slot["end_time"] for slot in times), key=get_time)
				classes.append(row)
		self.set("classes", classes)

		rows = {row.name: row for row in self.slots}
		self.set("slots", [])
		for slot in slots:
			row = self.append("slots", rows.get(slot.get("name")) or {})
			row.start_time, row.end_time = slot["start_time"], slot["end_time"]

	def replace_topics(self, month: date, topics: dict[str, str]) -> None:
		"""Set the topics of the given subjects in one month. Other subjects stay; no topics removes a subject."""
		kept = [row for row in self.topics if getdate(row.month) != month or row.subject not in topics]
		self.set("topics", kept)
		for subject, text in topics.items():
			lines = [line.strip() for line in text.splitlines() if line.strip()]
			if lines:
				self.append("topics", {"month": month, "subject": subject, "topics": "\n".join(lines)})

	def slots_of(self, row: Document) -> list[Document]:
		return [
			slot
			for slot in self.slots
			if get_time(row.start_time) <= get_time(slot.start_time)
			and get_time(slot.end_time) <= get_time(row.end_time)
		]

	def validate_rows(self):
		"""Sorting needs every day and time, and Frappe checks mandatory fields only after `validate`."""
		for row in (*self.slots, *self.classes):
			if not row.start_time or not row.end_time:
				frappe.throw(_("Every class time and class needs a start and an end."))
		for row in self.classes:
			if row.day not in DAYS:
				frappe.throw(_("Choose a day from Monday to Saturday."))

	def sort_rows(self):
		self.slots.sort(key=lambda slot: get_time(slot.start_time))
		self.classes.sort(key=lambda row: (DAYS.index(row.day), get_time(row.start_time)))
		for rows in (self.slots, self.classes):
			for idx, row in enumerate(rows, start=1):
				row.idx = idx

	def validate_slots(self):
		for slot in self.slots:
			if get_time(slot.end_time) <= get_time(slot.start_time):
				frappe.throw(_("Class time {0} must end after it starts.").format(time_range(slot)))
		for slot, following in pairwise(self.slots):
			if get_time(following.start_time) < get_time(slot.end_time):
				frappe.throw(
					_("Class times {0} and {1} overlap.").format(time_range(slot), time_range(following))
				)

	def validate_classes(self):
		starts = {get_time(slot.start_time) for slot in self.slots}
		ends = {get_time(slot.end_time) for slot in self.slots}
		for row in self.classes:
			if (
				get_time(row.start_time) not in starts
				or get_time(row.end_time) not in ends
				or get_time(row.end_time) <= get_time(row.start_time)
			):
				frappe.throw(
					_("{0} on {1} does not match the class times.").format(
						frappe.bold(row.subject), _(row.day)
					)
				)
		for row, following in pairwise(self.classes):
			if row.day == following.day and get_time(following.start_time) < get_time(row.end_time):
				frappe.throw(
					_("{0} and {1} overlap on {2}.").format(
						frappe.bold(row.subject), frappe.bold(following.subject), _(row.day)
					)
				)


def time_range(row: Document) -> str:
	return f"{format_time(row.start_time, 'h:mm a')} - {format_time(row.end_time, 'h:mm a')}"


def quarter_months(cohort: str, quarter: str) -> list[date]:
	"""The first day of each month. Quarters count from the start of the cohort, so two cohorts
	can be in different quarters on the same day; CS17 Quarter is shared by all cohorts."""
	first = QUARTERS.index(quarter) * MONTHS_IN_QUARTER
	return [add_months(first_month(cohort), first + offset) for offset in range(MONTHS_IN_QUARTER)]


def current_quarter(cohort: str) -> str:
	"""The first quarter before the cohort starts, and the last one after it ends."""
	start, today = first_month(cohort), getdate()
	months = (today.year - start.year) * 12 + today.month - start.month
	return QUARTERS[min(max(months // MONTHS_IN_QUARTER, 0), len(QUARTERS) - 1)]


def first_month(cohort: str) -> date:
	return get_first_day(frappe.db.get_value("CS17 Cohort", cohort, "start_date"))
