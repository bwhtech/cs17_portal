import type { FacultyMember } from '@/types'
import { dayjs } from '@/lib/dates'

export const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
export const QUARTERS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']

/** Times are "HH:mm", so they compare as text. */
export interface TimeRange {
	start_time: string
	end_time: string
}

export interface TimetableSlot extends TimeRange {
	name: string
}

export interface TimetableClass extends TimeRange {
	name: string
	day: string
	subject: string
	sub_heading: string | null
	teacher: FacultyMember | null
}

export interface SubjectTopics {
	subject: string
	topics: string[]
}

export interface ExamDate {
	name: string
	title: string
	/** Null when the exam has one date for all its subjects. */
	subject: string | null
	date: string
	end_date: string | null
}

export interface Holiday {
	name: string
	title: string
	date: string
	/** Null when it is one day. */
	end_date: string | null
}

export interface TimetableMonth {
	/** The first day of the month. */
	date: string
	topics: SubjectTopics[]
	exams: ExamDate[]
	holidays: Holiday[]
	/** The date of each Parents' Day. */
	parents_days: string[]
}

/** One quarter of one cohort. */
export interface Timetable {
	/** The quarters this one can be filled from. Only faculty get them, while there are no classes. */
	copy_from?: string[]
	cohort: string | null
	/** Null when the student has no cohort yet. */
	quarter: string | null
	slots: TimetableSlot[]
	classes: TimetableClass[]
	months: TimetableMonth[]
	/** The first month of the cohort. */
	starts_on: string | null
	/** The first day of each month that no quarter counts. */
	breaks: string[]
}

/** One box of the grid: a class over one or more class times, or a free one. */
export interface TimetableCell extends TimeRange {
	day: string
	class: TimetableClass | null
}

export function cellsOfDay(timetable: Timetable, day: string): TimetableCell[] {
	const classes = timetable.classes.filter((row) => row.day === day)
	const cells: TimetableCell[] = []
	for (const { start_time, end_time } of timetable.slots) {
		const current = classes.find((row) => row.start_time <= start_time && end_time <= row.end_time)
		if (current && cells.at(-1)?.class === current) continue
		const time = current ?? { start_time, end_time }
		cells.push({
			day,
			start_time: time.start_time,
			end_time: time.end_time,
			class: current ?? null,
		})
	}
	return cells
}

/** The free time between two class times, or null when one follows the other. */
export function breakBetween(before: TimeRange | undefined, after: TimeRange): TimeRange | null {
	if (!before || before.end_time >= after.start_time) return null
	return { start_time: before.end_time, end_time: after.start_time }
}

export function formatBreak(time: TimeRange): string {
	return `Break · ${formatTimeRange(time)}`
}

export function formatTime(time: string, format = 'h:mm A'): string {
	return dayjs(`2000-01-01T${time}`).format(format)
}

/** "10:00 – 11:30 AM", or "11:30 AM – 1:00 PM" across noon. */
export function formatTimeRange({ start_time, end_time }: TimeRange): string {
	const sameHalf = formatTime(start_time, 'A') === formatTime(end_time, 'A')
	return `${formatTime(start_time, sameHalf ? 'h:mm' : 'h:mm A')} – ${formatTime(end_time)}`
}

export function todayName(): string {
	return dayjs().format('dddd')
}

function isThisMonth(month: TimetableMonth): boolean {
	return dayjs().isSame(month.date, 'month')
}

/** The day to mark as today, or an empty string in another quarter. */
export function todayIn(timetable: Timetable): string {
	return timetable.months.some(isThisMonth) ? todayName() : ''
}

export function subjectsOf(timetable: Timetable): string[] {
	return [...new Set(timetable.classes.map((row) => row.subject))]
}

// Whole class names, so Tailwind finds them.
const SUBJECT_COLORS = [
	{ text: 'text-ink-blue-8', fill: 'bg-surface-blue-1', hover: 'hover:bg-surface-blue-2' },
	{ text: 'text-ink-violet-8', fill: 'bg-surface-violet-1', hover: 'hover:bg-surface-violet-2' },
	{ text: 'text-ink-green-8', fill: 'bg-surface-green-1', hover: 'hover:bg-surface-green-2' },
	{ text: 'text-ink-amber-8', fill: 'bg-surface-amber-1', hover: 'hover:bg-surface-amber-2' },
	{ text: 'text-ink-pink-8', fill: 'bg-surface-pink-1', hover: 'hover:bg-surface-pink-2' },
	{ text: 'text-ink-cyan-8', fill: 'bg-surface-cyan-1', hover: 'hover:bg-surface-cyan-2' },
]

/** Practice and free study have no teacher. */
export function taughtSubjects(timetable: Timetable): string[] {
	return [...new Set(timetable.classes.filter((row) => row.teacher).map((row) => row.subject))]
}

/** Taught subjects take a colour in the order they first appear; anything else has none. */
export function subjectColor(timetable: Timetable, subject: string) {
	const index = taughtSubjects(timetable).indexOf(subject)
	return index < 0 ? null : SUBJECT_COLORS[index % SUBJECT_COLORS.length]
}
