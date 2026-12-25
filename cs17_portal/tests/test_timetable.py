# Copyright (c) 2026, developers@bwh.tech and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, add_months, get_first_day, getdate

from cs17_portal import exam_dates, timetable
from cs17_portal.tests.test_api import make_cohort, make_profile, make_user

MORNING = {"start_time": "10:00", "end_time": "11:30"}
NOON = {"start_time": "11:30", "end_time": "13:00"}
AFTERNOON = {"start_time": "15:00", "end_time": "17:00"}


class TestTimetable(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.cohort = make_cohort("C701TEST")
		cls.other_cohort = make_cohort("C702TEST")
		cls.faculty_user = make_user("faculty701@cs17test.com")
		cls.other_faculty_user = make_user("faculty702@cs17test.com")
		cls.student_user = make_user("student701@cs17test.com")
		cls.other_student_user = make_user("student702@cs17test.com")
		make_profile("Faculty", cls.cohort, cls.faculty_user, "Faculty 701")
		make_profile("Faculty", cls.other_cohort, cls.other_faculty_user, "Faculty 702")
		make_profile("Student", cls.cohort, cls.student_user, "Student 701")
		make_profile("Student", cls.other_cohort, cls.other_student_user, "Student 702")

	def setUp(self):
		# Each test rolls back only with the class, so clear what the others left.
		frappe.db.delete("CS17 Exam", {"cohort": self.cohort})
		for name in frappe.get_all("CS17 Timetable", {"cohort": self.cohort}, pluck="name"):
			frappe.delete_doc("CS17 Timetable", name, force=True)
		for doctype in ("CS17 Break Month", "CS17 Timetable Topic", "CS17 Holiday", "CS17 Parents Day"):
			frappe.db.delete(doctype, {"parent": self.cohort, "parenttype": "CS17 Cohort"})
		# Q1 is January to March 2026.
		frappe.db.set_value("CS17 Cohort", self.cohort, "start_date", "2026-01-12")
		frappe.set_user(self.faculty_user)
		self.addCleanup(frappe.set_user, "Administrator")
		timetable.save_class_times(self.cohort, "Q1", [AFTERNOON, MORNING, NOON])

	def read(self) -> dict:
		return timetable.get_timetable(self.cohort, "Q1")

	def add(self, day: str = "Monday", time: dict = MORNING, subject: str = "English", **values) -> None:
		timetable.save_class(self.cohort, "Q1", day, **time, subject=subject, **values)

	def save_topics(self, topics: dict, month: str = "2026-02-01") -> None:
		timetable.save_topics(self.cohort, month, topics)

	def make_exam(self, *subjects: dict, **values) -> str:
		for code in {row["subject"] for row in subjects}:
			if not frappe.db.exists("CS17 Subject", code):
				frappe.get_doc(
					{"doctype": "CS17 Subject", "subject_code": code, "subject_name": code.title()}
				).insert(ignore_permissions=True)
		scale = frappe.get_doc(
			{
				"doctype": "CS17 Grading Scale",
				"scale_name": frappe.generate_hash(),
				"passing_percentage": 40,
				"bands": [{"grade": "A", "min_percent": 0, "max_percent": 100}],
			}
		).insert(ignore_permissions=True)
		exam = frappe.get_doc(
			{
				"doctype": "CS17 Exam",
				"cohort": self.cohort,
				"grading_scale": scale.name,
				"subjects": subjects,
				**values,
			}
		).insert(ignore_permissions=True)
		return exam.name

	def save_exam(
		self, exam: str, *subjects: dict, month: str = "2026-02-01", modified: str | None = None
	) -> None:
		modified = modified or str(frappe.db.get_value("CS17 Exam", exam, "modified"))
		exam_dates.save_exam(self.cohort, exam, month, modified, list(subjects))

	def exam_days(self, title: str) -> list[list[str]]:
		return [
			[row["date"] for row in month["exams"] if row["title"] == title]
			for month in self.read()["months"]
		]

	def slots(self) -> list[dict]:
		return self.read()["slots"]

	def test_student_sees_the_class_with_its_sub_heading_and_teacher(self):
		self.add(sub_heading="Grammar", teacher=self.faculty_user)

		frappe.set_user(self.student_user)
		week = timetable.get_my_timetable("Q1")

		self.assertEqual([slot["start_time"] for slot in week["slots"]], ["10:00", "11:30", "15:00"])
		[row] = week["classes"]
		self.assertEqual((row["subject"], row["sub_heading"]), ("English", "Grammar"))
		self.assertEqual(row["teacher"]["full_name"], "Faculty 701")

	def test_an_empty_quarter_takes_the_week_of_another(self):
		self.save_topics({"English": "Grammar"})
		copy = lambda quarter, source: timetable.copy_quarter(self.cohort, quarter, source)  # noqa: E731
		read = lambda quarter: timetable.get_timetable(self.cohort, quarter)  # noqa: E731
		self.assertEqual(read("Q2")["copy_from"], [])
		for source in ("Q1", "Q3", "Q9"):
			with self.assertRaisesRegex(frappe.ValidationError, f"{source} has no classes to copy"):
				copy("Q2", source)

		self.add(sub_heading="Grammar", teacher=self.faculty_user)
		# Q2 has other times but no class, so the times of Q1 take their place.
		timetable.save_class_times(self.cohort, "Q2", [{"start_time": "08:00", "end_time": "09:00"}])
		self.assertEqual(read("Q2")["copy_from"], ["Q1"])
		self.assertEqual(read("Q1")["copy_from"], [])
		copy("Q2", "Q1")

		def week(quarter: str) -> list[list[dict]]:
			data = read(quarter)
			return [
				[{key: row[key] for key in row if key != "name"} for row in data[table]]
				for table in ("slots", "classes")
			]

		self.assertEqual(week("Q2"), week("Q1"))
		self.assertEqual(week("Q2")[1][0]["teacher"]["full_name"], "Faculty 701")
		self.assertEqual([month["topics"] for month in read("Q2")["months"]], [[], [], []])
		self.assertEqual(read("Q2")["copy_from"], [])
		self.assertEqual(read("Q4")["copy_from"], ["Q1", "Q2"])
		with self.assertRaisesRegex(frappe.ValidationError, "Q2 already has classes"):
			copy("Q2", "Q1")

		# The copy is its own timetable. Clearing it leaves its times, and it can be filled again.
		timetable.clear_classes(self.cohort, "Q2")
		self.assertEqual(week("Q2"), [week("Q1")[0], []])
		self.assertEqual(len(read("Q1")["classes"]), 1)
		copy("Q2", "Q1")
		self.assertEqual(week("Q2"), week("Q1"))

	def test_student_of_another_cohort_does_not_see_it(self):
		self.add()
		frappe.set_user(self.other_student_user)
		self.assertEqual(timetable.get_my_timetable("Q1")["classes"], [])

	def test_only_faculty_of_the_cohort_can_read_and_edit(self):
		self.add()
		class_name = self.read()["classes"][0]["name"]
		for user in (self.student_user, self.other_faculty_user):
			frappe.set_user(user)
			for action in (
				self.read,
				self.add,
				lambda: timetable.save_class_times(self.cohort, "Q1", [MORNING]),
				lambda: timetable.delete_class(self.cohort, "Q1", class_name),
				lambda: self.save_topics({"Python": "Loops"}),
				lambda: timetable.save_breaks(self.cohort, ["2026-02-01"]),
				lambda: timetable.copy_quarter(self.cohort, "Q2", "Q1"),
				lambda: timetable.clear_classes(self.cohort, "Q1"),
				lambda: timetable.save_holidays(self.cohort, "2026-02-01", []),
			):
				with self.assertRaises(frappe.PermissionError):
					action()

	def test_edit_and_delete_a_class(self):
		self.add()
		self.add(day="Friday", subject="Frontend", class_name=self.read()["classes"][0]["name"])
		[row] = self.read()["classes"]
		self.assertEqual((row["day"], row["subject"]), ("Friday", "Frontend"))

		timetable.delete_class(self.cohort, "Q1", row["name"])
		self.assertEqual(self.read()["classes"], [])

	def test_a_long_class_blocks_every_time_it_covers(self):
		self.add("Saturday", {"start_time": "11:30", "end_time": "17:00"}, "Activity")
		with self.assertRaisesRegex(frappe.ValidationError, "overlap"):
			self.add("Saturday", AFTERNOON)
		self.add("Saturday", MORNING)

	def test_class_must_match_the_class_times(self):
		for time in (
			{"start_time": "10:15", "end_time": "11:30"},
			{"start_time": "15:00", "end_time": "13:00"},
		):
			with self.assertRaisesRegex(frappe.ValidationError, "does not match"):
				self.add(time=time)
		with self.assertRaisesRegex(frappe.ValidationError, "Choose a day"):
			self.add(day="Sunday")

	def test_classes_move_with_their_time(self):
		self.add()
		self.add("Saturday", {"start_time": "11:30", "end_time": "17:00"}, "Activity")
		morning, noon, afternoon = self.slots()
		timetable.save_class_times(
			self.cohort,
			"Q1",
			[{**morning, "start_time": "09:00"}, noon, {**afternoon, "end_time": "18:00"}],
		)
		self.assertEqual(
			[(row["start_time"], row["end_time"]) for row in self.read()["classes"]],
			[("09:00", "11:30"), ("11:30", "18:00")],
		)

	def test_removing_a_time_shortens_a_long_class_and_deletes_a_short_one(self):
		self.add("Monday", AFTERNOON)
		self.add("Saturday", {"start_time": "11:30", "end_time": "17:00"}, "Activity")
		morning, noon, _afternoon = self.slots()
		timetable.save_class_times(self.cohort, "Q1", [morning, noon])
		[row] = self.read()["classes"]
		self.assertEqual((row["subject"], row["end_time"]), ("Activity", "13:00"))

	def test_class_times_must_be_valid(self):
		for slots, message in (
			([], "at least one"),
			([{"start_time": "10:00", "end_time": ""}], "start and an end"),
			([{"start_time": "10:00", "end_time": "09:00"}], "must end after"),
			([MORNING, {"start_time": "11:00", "end_time": "12:00"}], "overlap"),
		):
			with self.assertRaisesRegex(frappe.ValidationError, message):
				timetable.save_class_times(self.cohort, "Q1", slots)

	def test_teacher_must_be_faculty_of_the_cohort(self):
		for user in (self.student_user, self.other_faculty_user):
			with self.assertRaisesRegex(frappe.ValidationError, "faculty member of this cohort"):
				self.add(teacher=user)

	def test_each_quarter_has_its_own_timetable(self):
		self.add()
		self.assertEqual(timetable.get_timetable(self.cohort, "Q2")["classes"], [])
		timetable.save_class_times(self.cohort, "Q2", [NOON])
		self.assertEqual(len(self.slots()), 3)
		self.assertEqual(len(self.read()["classes"]), 1)
		with self.assertRaisesRegex(frappe.ValidationError, "Q1 to Q6"):
			timetable.save_class_times(self.cohort, "Q7", [NOON])

	def test_quarters_count_from_the_start_of_the_cohort(self):
		this_month = get_first_day(getdate())
		for months_ago, quarter, month_of_quarter in (
			(-1, "Q1", None),
			(0, "Q1", 0),
			(2, "Q1", 2),
			(3, "Q2", 0),
			(13, "Q5", 1),
			(24, "Q6", None),
		):
			with self.subTest(months_ago=months_ago):
				start = add_days(add_months(this_month, -months_ago), 11)
				frappe.db.set_value("CS17 Cohort", self.cohort, "start_date", start)
				week = timetable.get_timetable(self.cohort)
				self.assertEqual(week["quarter"], quarter)
				self.assertEqual(len(week["months"]), 3)
				if month_of_quarter is not None:
					self.assertEqual(week["months"][month_of_quarter]["date"], str(this_month))

	def test_topics_belong_to_a_month_and_change_one_subject_at_a_time(self):
		self.save_topics({"Python": " Loops \n\nFunctions", "English": "Emails"})
		self.save_topics({"English": "Reports"})
		self.save_topics({"Python": "Lists"}, month="2026-03-01")

		frappe.set_user(self.student_user)
		january, february, march = timetable.get_my_timetable("Q1")["months"]
		self.assertEqual(january["topics"], [])
		self.assertEqual(
			{row["subject"]: row["topics"] for row in february["topics"]},
			{"Python": ["Loops", "Functions"], "English": ["Reports"]},
		)
		self.assertEqual(march["topics"], [{"subject": "Python", "topics": ["Lists"]}])

		frappe.set_user(self.faculty_user)
		self.save_topics({"Python": ""})
		self.assertEqual([row["subject"] for row in self.read()["months"][1]["topics"]], ["English"])
		with self.assertRaisesRegex(frappe.ValidationError, "not in any quarter"):
			self.save_topics({"Python": "Loops"}, month="2025-12-01")

	def test_exam_dates_of_the_month(self):
		self.make_exam(
			{"subject": "PY703", "exam_date": "2026-02-17"},
			{"subject": "WEB703", "exam_date": "2026-02-16"},
			exam_name="Quarter exam",
		)
		self.make_exam(
			{"subject": "PY703"}, exam_name="Unit test", start_date="2026-01-20", end_date="2026-01-22"
		)
		for title, is_published in (("Python midterm", 1), ("Draft", 0)):
			exam = frappe.get_doc(
				{
					"doctype": "CS17 Coding Exam",
					"title": title,
					"cohort": self.cohort,
					"opens_on": "2026-03-31 15:00:00",
					"last_start_on": "2026-03-31 15:30:00",
					"closes_on": "2026-03-31 18:00:00",
					"duration_minutes": 60,
				}
			).insert(ignore_permissions=True, ignore_mandatory=True)
			# Publishing needs questions, which do not matter here.
			exam.db_set("is_published", is_published)

		frappe.set_user(self.student_user)
		fields = ("title", "subject", "date", "end_date")
		self.assertEqual(
			[
				[tuple(exam[field] for field in fields) for exam in month["exams"]]
				for month in timetable.get_my_timetable("Q1")["months"]
			],
			[
				[("Unit test", None, "2026-01-20", "2026-01-22")],
				[
					("Quarter exam", "Web703", "2026-02-16", None),
					("Quarter exam", "Py703", "2026-02-17", None),
				],
				[("Python midterm", None, "2026-03-31", None)],
			],
		)
		self.assertEqual(timetable.get_my_timetable("Q2")["months"][0]["exams"], [])

	def test_exam_date_of_a_subject_is_within_the_exam(self):
		with self.assertRaisesRegex(frappe.ValidationError, "within the dates"):
			self.make_exam(
				{"subject": "PY703", "exam_date": "2026-02-20"},
				exam_name="Quarter exam",
				start_date="2026-02-16",
				end_date="2026-02-18",
			)

	def test_faculty_set_the_exam_dates_of_a_month(self):
		exam = self.make_exam(
			{"subject": "PY703", "exam_date": "2026-01-16", "max_marks": 40},
			{"subject": "WEB703", "exam_date": "2026-02-18", "max_marks": 60},
			{"subject": "MATH703", "exam_date": "2026-02-20", "max_marks": 50},
			exam_name="Quarter exam",
			start_date="2026-01-16",
			end_date="2026-02-20",
		)
		self.make_exam({"subject": "ENG703"}, exam_name="Other exam")
		frappe.set_user(self.faculty_user)

		def dates() -> list[tuple]:
			return [
				(row.subject, row.max_marks, row.exam_date and str(row.exam_date))
				for row in frappe.get_doc("CS17 Exam", exam).subjects
			]

		def days() -> tuple:
			return frappe.db.get_value("CS17 Exam", exam, ["start_date", "end_date"])

		# Maths leaves February but not the exam. Python is in January, so it stays as it is.
		self.save_exam(
			exam, {"subject": "WEB703", "date": "2026-02-19"}, {"subject": "ENG703", "date": "2026-02-23"}
		)
		self.assertEqual(
			dates(),
			[
				("PY703", 40, "2026-01-16"),
				("WEB703", 60, "2026-02-19"),
				("MATH703", 50, None),
				("ENG703", 100, "2026-02-23"),
			],
		)
		self.assertEqual([str(day) for day in days()], ["2026-01-16", "2026-02-23"])

		self.save_exam(exam)
		self.save_exam(exam, month="2026-01-01")
		self.assertEqual([date for _subject, _marks, date in dates()], [None] * 4)
		self.assertEqual(days(), (None, None))
		self.assertEqual(self.exam_days("Quarter exam"), [[], [], []])

	def test_subject_with_a_published_result_can_leave_a_month(self):
		exam = self.make_exam(
			{"subject": "PY703", "exam_date": "2026-02-16"},
			{"subject": "MATH703", "exam_date": "2026-02-18"},
			exam_name="Quarter exam",
		)
		student = frappe.db.get_value("CS17 Profile", {"user": self.student_user})
		result = frappe.get_doc({"doctype": "CS17 Result", "exam": exam, "student": student})
		result.insert(ignore_permissions=True)
		self.assertIn("MATH703", [row.subject for row in result.scores])
		result.db_set("is_published", 1)

		self.save_exam(exam, {"subject": "PY703", "date": "2026-02-16"})
		self.save_exam(exam, {"subject": "MATH703", "date": "2026-01-20"}, month="2026-01-01")
		self.assertEqual(self.exam_days("Quarter exam"), [["2026-01-20"], ["2026-02-16"], []])

	def test_faculty_create_the_exam_of_a_quarter(self):
		english = {"subject": "ENG703", "date": "2026-02-16"}
		self.make_exam({"subject": "ENG703"}, {"subject": "PY703"}, exam_name="Older exam")
		create = lambda *subjects, quarter="Q1", month="2026-02-01": exam_dates.create_exam(  # noqa: E731
			self.cohort, quarter, month, list(subjects)
		)
		for user in (self.student_user, self.other_faculty_user):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				create(english)

		frappe.set_user(self.faculty_user)
		with self.assertRaisesRegex(frappe.ValidationError, "At least one subject"):
			create()
		with self.assertRaisesRegex(frappe.ValidationError, "must be in March 2026"):
			create(english, month="2026-03-01")
		with self.assertRaisesRegex(frappe.ValidationError, "February 2026 is not in Q2"):
			create(english, quarter="Q2")

		create(english)
		self.assertEqual(self.exam_days("Q1"), [[], ["2026-02-16"], []])
		exam = next(row for row in exam_dates.get_exams(self.cohort)["exams"] if row["title"] == "Q1")
		doc = frappe.get_doc("CS17 Exam", exam["name"])
		self.assertTrue(doc.grading_scale)
		self.assertEqual(doc.quarter, frappe.db.exists("CS17 Quarter", "Q1"))
		with self.assertRaisesRegex(frappe.ValidationError, "Q1 already has an exam"):
			create({"subject": "PY703", "date": "2026-02-17"})

	def test_exam_changes_are_checked(self):
		exam = self.make_exam({"subject": "PY703"}, exam_name="Quarter exam")
		python = {"subject": "PY703", "date": "2026-02-16"}
		for user in (self.student_user, self.other_faculty_user):
			frappe.set_user(user)
			for action in (lambda: exam_dates.get_exams(self.cohort), lambda: self.save_exam(exam, python)):
				with self.assertRaises(frappe.PermissionError):
					action()
		with self.assertRaises(frappe.DoesNotExistError):
			exam_dates.save_exam(self.other_cohort, exam, "2026-02-01", "2026-01-01", [python])

		frappe.set_user(self.faculty_user)
		for rows, message in (
			([python, python], "more than once"),
			([{"date": "2026-02-16"}], "needs a subject and a date"),
			([{"subject": "PY703"}], "needs a subject and a date"),
			([{"subject": "PY703", "date": "2026-03-01"}], "must be in February 2026"),
		):
			with self.assertRaisesRegex(frappe.ValidationError, message):
				self.save_exam(exam, *rows)
		with self.assertRaisesRegex(frappe.ValidationError, "Someone else"):
			self.save_exam(exam, python, modified="2026-01-01 00:00:00")

	def months(self, quarter: str) -> list[str]:
		return [month["date"][:7] for month in timetable.get_timetable(self.cohort, quarter)["months"]]

	def test_a_break_month_makes_its_quarter_end_later(self):
		self.save_topics({"Python": "Loops"})
		self.save_topics({"Python": "Lists"}, month="2026-04-01")
		timetable.save_breaks(self.cohort, ["2026-02-01", "2026-07-01"])

		self.assertEqual(self.months("Q1"), ["2026-01", "2026-03", "2026-04"])
		self.assertEqual(self.months("Q2"), ["2026-05", "2026-06", "2026-08"])
		self.assertEqual(self.months("Q3"), ["2026-09", "2026-10", "2026-11"])
		# April moved to Q1 with its topics, and February keeps its own for later.
		self.assertEqual(self.read()["months"][2]["topics"], [{"subject": "Python", "topics": ["Lists"]}])
		with self.assertRaisesRegex(frappe.ValidationError, "not in any quarter"):
			self.save_topics({"Python": "Loops"})

		timetable.save_breaks(self.cohort, [])
		self.assertEqual(self.months("Q1"), ["2026-01", "2026-02", "2026-03"])
		self.assertEqual(self.read()["months"][1]["topics"], [{"subject": "Python", "topics": ["Loops"]}])
		with self.assertRaisesRegex(frappe.ValidationError, "before the cohort starts"):
			timetable.save_breaks(self.cohort, ["2025-12-01"])

	def test_a_break_opens_the_next_quarter_that_counts(self):
		this_month = get_first_day(getdate())
		frappe.db.set_value("CS17 Cohort", self.cohort, "start_date", add_months(this_month, -3))
		self.assertEqual(timetable.get_timetable(self.cohort)["quarter"], "Q2")
		timetable.save_breaks(self.cohort, [str(this_month)])
		week = timetable.get_timetable(self.cohort)
		self.assertEqual((week["quarter"], week["months"][0]["date"]), ("Q2", str(add_months(this_month, 1))))
		# A break before this month leaves it in Q1.
		timetable.save_breaks(self.cohort, [str(add_months(this_month, -1))])
		self.assertEqual(timetable.get_timetable(self.cohort)["quarter"], "Q1")

	def test_a_break_month_has_no_exams(self):
		exam = self.make_exam({"subject": "PY703", "exam_date": "2026-02-17"}, exam_name="Quarter exam")
		with self.assertRaisesRegex(frappe.ValidationError, "February 2026 has exams"):
			timetable.save_breaks(self.cohort, ["2026-02-01"])
		self.save_exam(exam, {"subject": "PY703", "date": "2026-03-17"}, month="2026-03-01")
		timetable.save_breaks(self.cohort, ["2026-02-01"])
		with self.assertRaisesRegex(frappe.ValidationError, "February 2026 is a break month"):
			self.save_exam(exam, {"subject": "PY703", "date": "2026-02-17"})

	def test_a_holiday_can_be_longer_than_a_day(self):
		def shown() -> list[list[tuple]]:
			months = self.read()["months"]
			return [[(row["date"], row["end_date"]) for row in month["holidays"]] for month in months]

		def save(month: str, date: str, end_date: str) -> None:
			holiday = {"date": date, "end_date": end_date, "title": "Break"}
			timetable.save_holidays(self.cohort, month, [holiday])

		save("2026-01-01", "2026-01-14", "2026-01-17")
		save("2026-02-01", "2026-02-27", "2026-03-02")
		january, across = ("2026-01-14", "2026-01-17"), ("2026-02-27", "2026-03-02")
		self.assertEqual(shown(), [[january], [across], [across]])

		# Editing the later month changes the one row, it does not add a second.
		save("2026-03-01", "2026-02-27", "2026-03-04")
		across = ("2026-02-27", "2026-03-04")
		self.assertEqual(shown(), [[january], [across], [across]])
		timetable.save_holidays(self.cohort, "2026-03-01", [])
		self.assertEqual(shown(), [[january], [], []])

		save("2026-01-01", "2026-01-14", "2026-01-14")
		self.assertEqual(shown()[0], [("2026-01-14", None)])
		with self.assertRaisesRegex(frappe.ValidationError, "cannot end before it starts"):
			save("2026-01-01", "2026-01-14", "2026-01-12")
		with self.assertRaisesRegex(frappe.ValidationError, "must be in March 2026"):
			save("2026-03-01", "2026-02-10", "2026-02-12")

	def test_parents_days_are_set_a_month_at_a_time(self):
		timetable.save_holidays(self.cohort, "2026-03-01", [], ["2026-03-14"])
		timetable.save_holidays(self.cohort, "2026-01-01", [], ["2026-01-24", "2026-01-10", "2026-01-24"])

		frappe.set_user(self.student_user)
		months = timetable.get_my_timetable("Q1")["months"]
		self.assertEqual(
			[month["parents_days"] for month in months], [["2026-01-10", "2026-01-24"], [], ["2026-03-14"]]
		)

		frappe.set_user(self.faculty_user)
		for wrong in ("2026-02-01", ""):
			with self.assertRaisesRegex(frappe.ValidationError, "must be in January 2026"):
				timetable.save_holidays(self.cohort, "2026-01-01", [], ["2026-01-10", wrong])
		timetable.save_holidays(self.cohort, "2026-03-01", [])
		timetable.save_holidays(self.cohort, "2026-01-01", [], [])
		months = self.read()["months"]
		self.assertEqual([month["parents_days"] for month in months], [[], [], ["2026-03-14"]])

	def test_holidays_are_set_a_month_at_a_time(self):
		republic_day = {"date": "2026-01-26", "title": "Republic Day"}
		timetable.save_holidays(self.cohort, "2026-01-01", [republic_day])
		timetable.save_holidays(
			self.cohort,
			"2026-03-01",
			[{"date": "2026-03-20", "title": "Eid"}, {"date": "2026-03-04", "title": " Holi "}],
		)
		timetable.save_holidays(self.cohort, "2026-02-01", [])

		frappe.set_user(self.student_user)
		self.assertEqual(
			[
				[(row["date"], row["title"]) for row in month["holidays"]]
				for month in timetable.get_my_timetable("Q1")["months"]
			],
			[[("2026-01-26", "Republic Day")], [], [("2026-03-04", "Holi"), ("2026-03-20", "Eid")]],
		)

		frappe.set_user(self.faculty_user)
		timetable.save_holidays(self.cohort, "2026-03-01", [])
		self.assertEqual([len(month["holidays"]) for month in self.read()["months"]], [1, 0, 0])
		for holiday, message in (
			({"date": "2026-03-04", "title": " "}, "needs a name and a date"),
			({"date": "", "title": "Holi"}, "needs a name and a date"),
			({"date": "2026-04-01", "title": "Holi"}, "must be in March 2026"),
		):
			with self.assertRaisesRegex(frappe.ValidationError, message):
				timetable.save_holidays(self.cohort, "2026-03-01", [holiday])
