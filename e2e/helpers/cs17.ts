import { APIRequestContext } from "@playwright/test";
import { callGetMethod, createDoc, deleteDoc, getList, updateDoc } from "./frappe";

export interface CS17Profile {
	name: string;
	profile_type: "Student" | "Faculty";
	first_name: string;
	last_name: string;
	full_name?: string;
	cohort?: string | null;
	user?: string | null;
	profile_picture?: string | null;
	creation?: string;
	modified?: string;
}

export interface UserProfileSummary {
	name: string;
	full_name: string;
	profile_type: "Student" | "Faculty";
	cohort: string | null;
	profile_picture: string | null;
}

// Markers used on test-created records so cleanup can find them.
const TEST_FIRST_NAME = "E2E";
const TEST_USER_DOMAIN = "@e2e.cs17.test";

export function generateProfileLastName(prefix = "Test"): string {
	const random = Math.random().toString(36).substring(2, 8);
	return `${prefix}-${Date.now()}-${random}`;
}

export async function createTestProfile(
	request: APIRequestContext,
	options: {
		profileType?: "Student" | "Faculty";
		firstName?: string;
		lastName?: string;
		cohort?: string;
		user?: string;
	} = {}
): Promise<CS17Profile> {
	return createDoc<CS17Profile>(request, "CS17 Profile", {
		profile_type: options.profileType ?? "Student",
		first_name: options.firstName ?? TEST_FIRST_NAME,
		last_name: options.lastName ?? generateProfileLastName(),
		cohort: options.cohort,
		user: options.user,
	});
}

export async function deleteTestProfile(request: APIRequestContext, name: string): Promise<void> {
	await deleteDoc(request, "CS17 Profile", name);
}

export async function createTestUser(
	request: APIRequestContext
): Promise<{ name: string; email: string }> {
	const email = `e2e-${Date.now()}-${Math.random()
		.toString(36)
		.substring(2, 8)}${TEST_USER_DOMAIN}`;

	const user = await createDoc<{ name: string }>(request, "User", {
		email,
		first_name: TEST_FIRST_NAME,
		send_welcome_email: 0,
		enabled: 1,
	});

	return { name: user.name, email };
}

export async function deleteTestUser(request: APIRequestContext, email: string): Promise<void> {
	const [user] = await getList<{ name: string }>(request, "User", { filters: { email } });
	await deleteDoc(request, "User", user.name);
}

export async function getProfileForUser(
	request: APIRequestContext,
	user: string
): Promise<CS17Profile | null> {
	const profiles = await getList<CS17Profile>(request, "CS17 Profile", {
		fields: ["name", "profile_type", "full_name"],
		filters: { user },
		limit: 1,
	});
	return profiles[0] ?? null;
}

export async function getUserProfile(
	request: APIRequestContext
): Promise<UserProfileSummary | null> {
	return callGetMethod<UserProfileSummary | null>(request, "cs17_portal.api.get_user_profile");
}

export interface CS17Cohort {
	name: string;
	cohort_code: string;
	start_date: string;
}

export interface CS17Assignment {
	name: string;
	title: string;
	cohort: string;
	submission_type: string;
	assignment_type?: string;
	due_date?: string;
	is_published?: number;
}

export interface TestStudent {
	user: string;
	email: string;
	password: string;
	profileName: string;
	cohort: string;
}

const TEST_COHORT_PREFIX = "E2E-";
export const TEST_ASSIGNMENT_PREFIX = "E2E Assignment";

export function generateCohortCode(): string {
	const suffix = Date.now().toString().slice(-7);
	return `${TEST_COHORT_PREFIX}${suffix}`;
}

export async function createTestCohort(
	request: APIRequestContext,
	options: { cohortCode?: string; startDate?: string } = {}
): Promise<CS17Cohort> {
	return createDoc<CS17Cohort>(request, "CS17 Cohort", {
		cohort_code: options.cohortCode ?? generateCohortCode(),
		start_date: options.startDate ?? "2026-01-01",
	});
}

// Assignment.before_insert requires the API session (Administrator) to be Faculty.
export async function createTestAssignment(
	request: APIRequestContext,
	options: {
		cohort: string;
		submissionType?: string;
		title?: string;
		assignmentType?: string;
		dueDate?: string;
		isPublished?: boolean;
		topic?: string;
	}
): Promise<CS17Assignment> {
	const submissionType = options.submissionType ?? "Any";
	return createDoc<CS17Assignment>(request, "CS17 Assignment", {
		title: options.title ?? `${TEST_ASSIGNMENT_PREFIX} ${submissionType} ${Date.now()}`,
		cohort: options.cohort,
		submission_type: submissionType,
		assignment_type: options.assignmentType ?? "Not Graded",
		due_date: options.dueDate ?? "2030-01-01 00:00:00",
		is_published: options.isPublished === false ? 0 : 1,
		topic: options.topic,
	});
}

export async function cleanupTestAssignments(
	request: APIRequestContext,
	cohort: string
): Promise<void> {
	const assignments = await getList<CS17Assignment>(request, "CS17 Assignment", {
		fields: ["name"],
		filters: { cohort, title: ["like", `${TEST_ASSIGNMENT_PREFIX}%`] },
		limit: 200,
	});
	for (const assignment of assignments) {
		try {
			await deleteDoc(request, "CS17 Assignment", assignment.name);
		} catch (error) {
			console.warn(`Failed to delete assignment ${assignment.name}:`, error);
		}
	}
}

export interface CS17Submission {
	name: string;
	assignment: string;
	student: string;
	full_name?: string;
	submission_document?: string | null;
	submission_url?: string | null;
}

export async function createTestSubmission(
	request: APIRequestContext,
	options: { assignment: string; student: string; fileUrl?: string }
): Promise<CS17Submission> {
	return createDoc<CS17Submission>(request, "CS17 Assignment Submission", {
		assignment: options.assignment,
		student: options.student,
		submission_document: options.fileUrl ?? "/files/report.pdf",
		submitted_at: "2026-01-01 00:00:00",
	});
}

export async function cleanupTestSubmissions(
	request: APIRequestContext,
	cohort: string
): Promise<void> {
	const submissions = await getList<{ name: string }>(request, "CS17 Assignment Submission", {
		fields: ["name"],
		filters: {
			full_name: ["like", `${TEST_FIRST_NAME} %`],
			assignment: ["like", `%-${cohort}-%`],
		},
		limit: 500,
	});
	for (const submission of submissions) {
		try {
			await deleteDoc(request, "CS17 Assignment Submission", submission.name);
		} catch (error) {
			console.warn(`Failed to delete submission ${submission.name}:`, error);
		}
	}
}

export async function cleanupTestGrades(
	request: APIRequestContext,
	cohort: string
): Promise<void> {
	const grades = await getList<{ name: string }>(request, "CS17 Assignment Grade", {
		fields: ["name"],
		filters: {
			full_name: ["like", `${TEST_FIRST_NAME} %`],
			assignment: ["like", `%-${cohort}-%`],
		},
		limit: 500,
	});
	for (const grade of grades) {
		try {
			await deleteDoc(request, "CS17 Assignment Grade", grade.name);
		} catch (error) {
			console.warn(`Failed to delete grade ${grade.name}:`, error);
		}
	}
}

export interface CS17Announcement {
	name: string;
	title: string;
	content: string;
	alert_variant: string;
	cohort?: string | null;
	is_dismissible?: number;
	is_published?: number;
	published_date?: string | null;
	publish_on?: string | null;
}

export const TEST_ANNOUNCEMENT_PREFIX = `E2E Announcement ${Date.now()}`;

export async function cleanupTestAnnouncements(request: APIRequestContext): Promise<void> {
	const announcements = await getList<{ name: string }>(request, "CS17 Announcement", {
		fields: ["name"],
		filters: { title: ["like", `${TEST_ANNOUNCEMENT_PREFIX}%`] },
		limit: 200,
	});
	for (const announcement of announcements) {
		try {
			await deleteDoc(request, "CS17 Announcement", announcement.name);
		} catch (error) {
			console.warn(`Failed to delete announcement ${announcement.name}:`, error);
		}
	}
}

// Gives the API session user a Faculty profile so it can seed assignments.
// Returns the created profile name, or null if one already existed.
export async function ensureSessionFaculty(
	request: APIRequestContext,
	user = "Administrator"
): Promise<string | null> {
	const existing = await getProfileForUser(request, user);
	if (existing) return null;
	const created = await createTestProfile(request, {
		profileType: "Faculty",
		user,
	});
	return created.name;
}

export async function createTestStudent(
	request: APIRequestContext,
	cohort: string
): Promise<TestStudent> {
	const suffix = `${Date.now()}-${Math.random().toString(36).substring(2, 8)}`;
	const email = `e2e-student-${suffix}${TEST_USER_DOMAIN}`;
	const password = "e2e-Test-Pass-123";

	const user = await createDoc<{ name: string }>(request, "User", {
		email,
		first_name: TEST_FIRST_NAME,
		new_password: password,
		send_welcome_email: 0,
		enabled: 1,
		roles: [{ role: "CS17 Student" }],
	});

	const profile = await createTestProfile(request, {
		profileType: "Student",
		user: user.name,
		cohort,
	});

	return { user: user.name, email, password, profileName: profile.name, cohort };
}

export interface TestFaculty {
	user: string;
	email: string;
	password: string;
	profileName: string;
}

export async function createTestFaculty(
	request: APIRequestContext,
	roles: string[] = ["System Manager"]
): Promise<TestFaculty> {
	const suffix = `${Date.now()}-${Math.random().toString(36).substring(2, 8)}`;
	const email = `e2e-faculty-${suffix}${TEST_USER_DOMAIN}`;
	const password = "e2e-Test-Pass-123";

	const user = await createDoc<{ name: string }>(request, "User", {
		email,
		first_name: TEST_FIRST_NAME,
		new_password: password,
		send_welcome_email: 0,
		enabled: 1,
		roles: roles.map((role) => ({ role })),
	});

	const profile = await createTestProfile(request, {
		profileType: "Faculty",
		user: user.name,
	});

	return { user: user.name, email, password, profileName: profile.name };
}

export const TEST_EXAM_PREFIX = "E2E Exam";

export interface TestResult {
	result: string;
	exam: string;
	examName: string;
	subject: string;
	subjectName: string;
	marks: string;
	scale: string;
}

/**
 * A published result for one student, with the whole chain an exam needs
 * behind it: a subject, a grading scale, the exam itself and the marks the
 * result rolls up. Nothing on a result is typed — every total, grade and
 * pass/fail below is derived from `marksObtained` when the result saves.
 */
export async function createTestResult(
	request: APIRequestContext,
	options: {
		cohort: string;
		student: string;
		marksObtained?: number;
		maxMarks?: number;
	}
): Promise<TestResult> {
	const suffix = `${Date.now()}-${Math.random().toString(36).substring(2, 8)}`;
	const maxMarks = options.maxMarks ?? 100;
	const marksObtained = options.marksObtained ?? 82;

	const subjectName = `E2E Subject ${suffix}`;
	const subject = await createDoc<{ name: string }>(request, "CS17 Subject", {
		subject_code: `E2E-${suffix}`,
		subject_name: subjectName,
		is_active: 1,
	});

	// Not `is_default`: that flag unsets itself on every other scale on the site.
	const scale = await createDoc<{ name: string }>(request, "CS17 Grading Scale", {
		scale_name: `E2E Scale ${suffix}`,
		passing_percentage: 40,
		bands: [
			{ grade: "F", min_percent: 0, max_percent: 39.99 },
			{ grade: "P", min_percent: 40, max_percent: 100 },
		],
	});

	const examName = `${TEST_EXAM_PREFIX} ${suffix}`;
	const exam = await createDoc<{ name: string }>(request, "CS17 Exam", {
		exam_name: examName,
		cohort: options.cohort,
		grading_scale: scale.name,
		subjects: [
			{
				subject: subject.name,
				max_marks: maxMarks,
				grading_scale: scale.name,
			},
		],
	});

	// No pattern on the exam row, so the subject is marked as a single total.
	const marks = await createDoc<{ name: string }>(request, "CS17 Subject Marks", {
		exam: exam.name,
		student: options.student,
		subject: subject.name,
		components: [{ component: "Total", marks_obtained: marksObtained }],
	});

	// Publishing is blocked while a subject has no marks, so this comes last.
	const result = await createDoc<{ name: string }>(request, "CS17 Result", {
		exam: exam.name,
		student: options.student,
		is_published: 1,
		published_on: "2026-01-01 00:00:00",
	});

	return {
		result: result.name,
		exam: exam.name,
		examName,
		subject: subject.name,
		subjectName,
		marks: marks.name,
		scale: scale.name,
	};
}

/** Children before parents, or the exam refuses to go while marks point at it. */
export async function cleanupTestResult(
	request: APIRequestContext,
	seeded: TestResult
): Promise<void> {
	for (const [doctype, name] of [
		["CS17 Result", seeded.result],
		["CS17 Subject Marks", seeded.marks],
		["CS17 Exam", seeded.exam],
		["CS17 Subject", seeded.subject],
		["CS17 Grading Scale", seeded.scale],
	] as const) {
		try {
			await deleteDoc(request, doctype, name);
		} catch (error) {
			console.warn(`Failed to delete ${doctype} ${name}:`, error);
		}
	}
}

export interface TestDefaultScale {
	scale: string;
	previousDefault: string | null;
}

export async function createTestDefaultScale(
	request: APIRequestContext
): Promise<TestDefaultScale> {
	const [previousDefault] = await getList<{ name: string }>(request, "CS17 Grading Scale", {
		fields: ["name"],
		filters: { is_default: 1 },
		limit: 1,
	});
	const scale = await createDoc<{ name: string }>(request, "CS17 Grading Scale", {
		scale_name: `E2E Scale ${Date.now()}`,
		passing_percentage: 40,
		is_default: 1,
		bands: [
			{ grade: "E", min_percent: 0, max_percent: 39.99 },
			{ grade: "D", min_percent: 40, max_percent: 54.99 },
			{ grade: "C", min_percent: 55, max_percent: 69.99 },
			{ grade: "B", min_percent: 70, max_percent: 84.99 },
			{ grade: "A", min_percent: 85, max_percent: 100 },
		],
	});
	return { scale: scale.name, previousDefault: previousDefault?.name ?? null };
}

export async function cleanupTestDefaultScale(
	request: APIRequestContext,
	seeded: TestDefaultScale
): Promise<void> {
	try {
		if (seeded.previousDefault) {
			await updateDoc(request, "CS17 Grading Scale", seeded.previousDefault, {
				is_default: 1,
			});
		} else {
			await updateDoc(request, "CS17 Grading Scale", seeded.scale, {
				is_default: 0,
			});
		}
	} catch (error) {
		console.warn("Failed to put the default grading scale back:", error);
	}
	try {
		await deleteDoc(request, "CS17 Grading Scale", seeded.scale);
	} catch (error) {
		console.warn(`Failed to delete grading scale ${seeded.scale}:`, error);
	}
}
