# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

import re
from datetime import date

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, get_first_day, get_last_day, getdate

QUARTERS = ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6")
MONTHS_IN_QUARTER = 3


class CS17Cohort(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from cs17_portal.cs17_portal.doctype.cs17_break_month.cs17_break_month import CS17BreakMonth
		from cs17_portal.cs17_portal.doctype.cs17_holiday.cs17_holiday import CS17Holiday
		from cs17_portal.cs17_portal.doctype.cs17_parents_day.cs17_parents_day import CS17ParentsDay
		from cs17_portal.cs17_portal.doctype.cs17_timetable_topic.cs17_timetable_topic import (
			CS17TimetableTopic,
		)

		break_months: DF.Table[CS17BreakMonth]
		cohort_code: DF.Data
		disabled: DF.Check
		holidays: DF.Table[CS17Holiday]
		parents_days: DF.Table[CS17ParentsDay]
		start_date: DF.Date
		topics: DF.Table[CS17TimetableTopic]
	# end: auto-generated types

	def validate(self):
		if self.cohort_code and self.has_value_changed("cohort_code"):
			self.validate_cohort_code(self.cohort_code)
		for row in (*self.break_months, *self.topics):
			row.month = get_first_day(row.month)
		for row in self.holidays:
			if row.end_date and getdate(row.end_date) < getdate(row.date):
				frappe.throw(_("{0} cannot end before it starts.").format(row.title))
			if row.end_date and getdate(row.end_date) == getdate(row.date):
				row.end_date = None

	def quarter_months(self, quarter: str) -> list[date]:
		"""The first day of each month. Quarters count from the start of the cohort, so two cohorts
		can be in different quarters on the same day; CS17 Quarter is shared by all cohorts."""
		first = QUARTERS.index(quarter) * MONTHS_IN_QUARTER
		return self.months()[first : first + MONTHS_IN_QUARTER]

	def current_quarter(self) -> str:
		"""The quarter of this month, or of the next one that counts during a break."""
		this_month = get_first_day(getdate())
		past = sum(month < this_month for month in self.months())
		return QUARTERS[min(past // MONTHS_IN_QUARTER, len(QUARTERS) - 1)]

	def months(self) -> list[date]:
		"""Every month that counts. A break month is skipped, so its quarter ends a month later."""
		breaks = self.breaks()
		months = []
		month = get_first_day(self.start_date)
		while len(months) < len(QUARTERS) * MONTHS_IN_QUARTER:
			if month not in breaks:
				months.append(month)
			month = add_months(month, 1)
		return months

	def breaks(self) -> set[date]:
		return {getdate(row.month) for row in self.break_months}

	def replace_topics(self, month: date, topics: dict[str, str]) -> None:
		"""Set the topics of the given subjects in one month. Other subjects stay; no topics removes a subject."""
		kept = [row for row in self.topics if getdate(row.month) != month or row.subject not in topics]
		self.set("topics", kept)
		for subject, text in topics.items():
			lines = [line.strip() for line in text.splitlines() if line.strip()]
			if lines:
				self.append("topics", {"month": month, "subject": subject, "topics": "\n".join(lines)})
		for idx, row in enumerate(self.topics, start=1):
			row.idx = idx

	def holidays_in(self, month: date) -> list[Document]:
		"""The holidays with a day in the month. One that crosses into the next month is in both."""
		return [
			row
			for row in self.holidays
			if getdate(row.date) <= get_last_day(month) and getdate(row.end_date or row.date) >= month
		]

	def replace_holidays(self, month: date, holidays: list[dict]) -> None:
		"""Set the holidays with a day in one month. Others stay."""
		replaced = self.holidays_in(month)
		rows = [row for row in self.holidays if row not in replaced]
		rows += [frappe.new_doc("CS17 Holiday", **row) for row in holidays]
		rows.sort(key=lambda row: getdate(row.date))
		for idx, row in enumerate(rows, start=1):
			row.idx = idx
		self.set("holidays", rows)

	def parents_days_in(self, month: date) -> list[date]:
		return sorted(getdate(row.date) for row in self.parents_days if get_first_day(row.date) == month)

	def replace_parents_days(self, month: date, days: set[date]) -> None:
		"""Set the Parents' Days of one month. Other months stay."""
		others = {getdate(row.date) for row in self.parents_days if get_first_day(row.date) != month}
		self.set("parents_days", [{"date": day} for day in sorted(others | days)])

	def before_rename(self, old: str, new: str, merge: bool = False):
		self.validate_cohort_code(new)

	def validate_cohort_code(self, cohort_code: str):
		if not re.fullmatch(r"[\w\- /]+", cohort_code):
			frappe.throw(
				_(
					"Cohort Code {0} can only have letters, numbers, spaces, hyphens (-), underscores (_) and slashes (/)."
				).format(frappe.bold(cohort_code))
			)
		if cohort_code.strip().upper() == "GEN":
			frappe.throw(
				_("Cohort Code {0} is kept for students who have no cohort.").format(frappe.bold(cohort_code))
			)
