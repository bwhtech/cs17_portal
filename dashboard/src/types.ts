/**
 * Shapes returned by `cs17_portal.api` and the doctypes behind it.
 *
 * Frappe sends Check fields as 0/1 and Float/Int as numbers; optional fields
 * are `null` rather than absent, so most of these are `T | null` and not `T?`.
 */

/** A Frappe Check field. */
export type Bool = 0 | 1

/** `CS17 Profile` — the boot record for the signed-in user. */
export interface CS17Profile {
	name: string
	full_name: string
	first_name: string
	last_name: string
	profile_type: 'Student' | 'Faculty' | 'Guardian'
	cohort: string | null
	profile_picture: string | null
}

export interface NewStudent {
	row: number
	first_name: string
	last_name: string
	email: string
	cohort: string
	error: string | null
}

/** `CS17 Assignment`. */
export interface CS17Assignment {
	name: string
	title: string
	/** Student lists only: an answer sheet is shown and has this student's answers. */
	has_answers?: boolean
	/** Student lists only: this student's own submission. */
	submission?: CS17Submission | null
	description?: string | null
	/** Empty means the whole cohort. */
	students?: string[]
	/** 0 means the whole cohort. */
	student_count?: number
	due_date: string
	cohort?: string
	quarter?: string | null
	topic?: string | null
	difficulty?: Difficulty | '' | null
	submission_type?: SubmissionType
	assignment_type?: AssignmentType
	/** `Grade` or `Marks` — the field is named `remarks` in the doctype. */
	remarks?: EvaluationType | '' | null
	max_marks?: number
	is_published?: Bool
	publish_on?: string | null
	modified?: string
	/** Only on the faculty list. */
	submission_count?: number
	/** Only from `get_assignment_submissions`. */
	can_check_with_ai?: boolean
	starter_code?: string | null
	test_cases?: PythonTestCase[]
	sample_tests?: PythonTestCase[]
	hidden_test_count?: number
	solutions?: PythonSolution[]
	show_solutions?: Bool
	watch_tab_switches?: Bool
	time_limit?: number
	attempts_allowed?: number
	next_attempt?: number | null
	/** Only from `get_student_assignment`: the student can no longer revise. */
	is_closed?: boolean
	started_at?: string
	ends_at?: string
	/** The server's clock, sent with a timed assignment. */
	now?: string
	late_until?: string | null
	late_penalty?: number
	rubric?: { criterion: string; marks: number }[]
	hint_after_failed_runs?: number
	max_hints?: number
}

export interface PythonTestCase {
	input: string
	expected_output: string
	is_hidden?: Bool
}

/** `CS17 Python Solution`. */
export interface PythonSolution {
	label: string
	code: string
}

/** `CS17 Code Comment`. */
export interface CodeComment {
	name: string
	line: number
	comment: string
	owner: string
}

export interface StudentCodeComment extends Omit<CodeComment, 'owner'> {
	/** The commented line of the submitted code. */
	code: string
}

/** `CS17 Assignment Submission`. */
export interface CS17Submission {
	name: string
	student: string
	full_name?: string
	assignment?: string
	assignment_title?: string
	submission_document?: string | null
	submission_url?: string | null
	submitted_at: string
	project?: string | null
	returned_on?: string | null
	code?: string | null
	/** Faculty views only: the raw ToDo assignment JSON array. */
	_assign?: string | null
	grade?: CS17Grade | null
}

export interface SubmissionRevision {
	name: string
	returned_on: string
	reason: string
	submitted_at: string | null
	submission_document: string | null
	submission_url: string | null
	code: string | null
	grade: string | null
	marks_obtained: number
	graded_by: string | null
	remarks: string | null
}

export type AnswerStatus = 'Correct' | 'Half' | 'Incorrect' | ''

export interface AnswerTask {
	number: string
	task: string
	expected: string
	scored: boolean
}

export interface AnswerResult {
	remark: string
	status: AnswerStatus
}

export interface AnswerSummary {
	label: string
	value: string
}

export interface AnswerSheet {
	tasks: AnswerTask[]
	students: {
		column: string
		student: string | null
		results: AnswerResult[]
		summary: AnswerSummary[]
	}[]
	note: string
}

export type StudentAnswer = AnswerTask & AnswerResult

export interface CS17Student {
	student: string
	full_name: string
}

/** `CS17 Assignment Grade`. */
export interface CS17Grade {
	name?: string
	assignment?: string
	submission?: string | null
	marks_obtained: number | null
	grade: string | null
	remarks?: string | null
	evaluation_type?: EvaluationType | '' | null
	full_name?: string
	assignment_title?: string
	is_published?: Bool
	published_on?: string | null
	voice_remark?: string | null
	/** The criteria as they were when graded. */
	rubric_scores?: { criterion: string; marks: number; max_marks: number }[]
}

/** `CS17 Announcement`. */
export interface CS17Announcement {
	name: string
	title: string
	content: string | null
	alert_variant: AlertVariant
	cohort: string | null
	is_dismissible: Bool
	is_published?: Bool
	published_date?: string | null
	publish_on?: string | null
	can_edit?: boolean
}

export interface NotificationLog {
	name: string
	subject: string
	document_name: string
	creation: string
}

export type ProjectType = 'Scratch' | 'Python' | 'Web'

/** `CS17 Project` — a saved Scratch project, Python program or web page. */
export interface CS17Project {
	name: string
	project_title: string
	project_type: ProjectType
	assignment?: string | null
	sb3_file: string | null
	thumbnail?: string | null
	code?: string | null
	/** Only from `list_my_projects`: the first lines of a Python project's code. */
	code_preview?: string
	last_saved_at: string | null
	is_submitted?: boolean
}

/**
 * One row of `CS17 Result.scores` — a subject as it was graded. Students and
 * guardians get the grade only; the marks come with faculty reads.
 */
export interface CS17ResultSubjectScore {
	subject: string
	subject_name: string | null
	max_marks?: number
	marks_obtained?: number
	percentage?: number
	grade: string | null
	is_pass: Bool
	remarks: string | null
	parts?: CS17ResultSubjectPart[]
}

export interface CS17ResultSubjectPart {
	component: string
	section: string | null
	marks_obtained: number
	max_marks: number
}

/**
 * One row of `CS17 Result.assignments`. Reported beside the subjects, never
 * counted into them — a Marks assignment fills `marks_obtained`, a Grade one
 * fills `grade`, and a Not Graded one fills neither.
 */
export interface CS17ResultAssignmentScore {
	assignment: string
	assignment_title: string | null
	assignment_type: AssignmentType | null
	evaluation_type: EvaluationType | '' | null
	max_marks?: number
	marks_obtained?: number | null
	grade: string | null
	is_submitted: Bool
	is_graded: Bool
	due_date: string | null
}

/** A row of `get_student_results` — the report card without its tables. */
export interface CS17ResultSummary {
	name: string
	exam: string
	exam_name: string
	quarter: string | null
	total_marks_obtained?: number
	total_max_marks?: number
	percentage?: number
	overall_grade: string | null
	result_status: 'Pass' | 'Fail' | null
	published_on: string | null
}

/** `get_student_result` — one summary with its subject and assignment rows. */
export interface CS17Result extends CS17ResultSummary {
	cohort: string | null
	student_name: string | null
	remarks: string | null
	scores: CS17ResultSubjectScore[]
	assignments: CS17ResultAssignmentScore[]
}

/** One row of `list_cohort_submissions`. */
export interface CohortSubmission {
	name: string
	student: string
	full_name: string
	assignment: string
	assignment_title: string
	submission_type: SubmissionType | null
	max_marks: number
	evaluation_type: EvaluationType | '' | null
	submitted_at: string
	marks_obtained: number | null
	grade: string | null
	graded: boolean
	/** Only from `get_submission`. */
	can_check_with_ai?: boolean
}

export interface FacultyDashboard {
	to_grade: {
		submissions: Pick<
			CohortSubmission,
			'name' | 'full_name' | 'assignment' | 'assignment_title' | 'submitted_at'
		>[]
		total: number
	}
	due_soon: { name: string; title: string; due_date: string; submitted: number; total: number }[]
	live_exams: { name: string; title: string; closes_on: string }[]
}

export type PairedSubmission = Pick<CS17Submission, 'name' | 'student' | 'full_name'>

export interface SimilarPair {
	similarity: number
	submissions: [PairedSubmission, PairedSubmission]
}

export interface AISettings {
	model: string | null
	other_models: string | null
	has_api_key: boolean
}

/** `get_my_ai_model`: the models a faculty can pick, default first, and theirs. */
export interface FacultyAIModel {
	models: string[]
	model: string | null
}

export interface AIGradeDraft {
	marks_obtained: number | null
	grade: string | null
	remarks: string
}

/** One row of `get_faculty_members`. */
export interface FacultyMember {
	user: string
	full_name: string
	profile_picture?: string | null
}

export interface GradeBand {
	grade: string
	min_percent: number
}

/**
 * `get_student_assignments`, `get_student_grades` and
 * `get_student_announcements` all answer with their rows plus the timestamp of
 * the next scheduled publish, so a page can wake up exactly when one lands
 * instead of only waiting for the poll. See `usePolling`.
 */
export interface StudentAssignmentsResponse {
	assignments: CS17Assignment[]
	next_publish_on: string | null
}

export interface StudentUpcomingAssignmentsResponse extends StudentAssignmentsResponse {
	grades: CS17Grade[]
}

export interface StudentGradesResponse {
	grades: CS17Grade[]
	next_publish_on: string | null
}

export interface StudentAnnouncementsResponse {
	announcements: CS17Announcement[]
	next_publish_on: string | null
}

// ---------------------------------------------------------------------------
// Enums, kept as const arrays so a Select can render the same list it validates
// ---------------------------------------------------------------------------

export const SUBMISSION_TYPES = ['Any', 'PDF', 'URL', 'Image', 'ZIP', 'Scratch', 'Python'] as const
export type SubmissionType = (typeof SUBMISSION_TYPES)[number]

export const ASSIGNMENT_TYPES = ['Graded', 'Not Graded'] as const
export type AssignmentType = (typeof ASSIGNMENT_TYPES)[number]

export const DIFFICULTIES = ['Easy', 'Medium', 'Hard', 'Extra hard'] as const
export type Difficulty = (typeof DIFFICULTIES)[number]

/** How a graded assignment is scored. `''` on a Not Graded assignment. */
export const EVALUATION_TYPES = ['Grade', 'Marks'] as const
export type EvaluationType = (typeof EVALUATION_TYPES)[number]

export const GRADE_SCALE = ['A', 'B', 'C', 'D', 'E'] as const
export type GradeLetter = (typeof GRADE_SCALE)[number]

export const ALERT_VARIANTS = ['info', 'warning', 'error'] as const
export type AlertVariant = (typeof ALERT_VARIANTS)[number]

export const FEEDBACK_CATEGORIES = ['Food', 'Stay', 'Other'] as const

/** The publishing choice shared by the assignment and announcement forms. */
export type PublishMode = 'draft' | 'now' | 'schedule'

declare global {
	interface Window {
		/** Boot keys written by `frappe-ui/vite`'s jinjaBootData plugin. */
		current_user?: string
		profile?: CS17Profile | null
		csrf_token?: string
		system_timezone?: string
		site_name?: string
		frappe_version?: string
		read_only_mode?: boolean
	}
}

/** A row of `get_faculty_results`: one student's result, published or not. */
export interface FacultyResultSummary extends CS17ResultSummary {
	total_marks_obtained: number
	total_max_marks: number
	percentage: number
	cohort: string
	student: string
	student_name: string | null
	is_published: Bool
}

/** `get_faculty_result`: the report card, with whose it is and whether it is out. */
export interface FacultyResult extends CS17Result {
	student: string
	is_published: Bool
}

export interface ClassReportRow {
	student: string
	full_name: string
	given: number
	submitted: number
	missing: number
	late: number
	average: number | null
	grade: string | null
}

export interface AssignmentActivity {
	assignment: string
	title: string
	typed: boolean
	runs: number
	passed: number | null
	total: number | null
	submitted: boolean
	first_active_at: string
	last_active_at: string
}

export interface StudentActivity {
	student: string
	full_name: string
	opened: number
	typed: number
	ran: number
	submitted: number
	last_active_at: string | null
	assignments: AssignmentActivity[]
}

export interface NotStartedAssignment {
	assignment: string
	title: string
	due_date: string | null
	topic: string | null
}

export interface ClassActivity {
	date: string
	students: StudentActivity[]
}

export interface StudentOverviewAssignment extends CS17Assignment {
	tab_leave_count: number
}

export interface StudentOverviewResult extends CS17ResultSummary {
	is_published: Bool
}

export interface StudentOverview {
	student: Pick<CS17Profile, 'name' | 'full_name' | 'cohort' | 'profile_picture'>
	assignments: StudentOverviewAssignment[]
	results: StudentOverviewResult[]
}
