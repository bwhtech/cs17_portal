import { expect, Locator, Page, test } from "@playwright/test";
import {
	CS17Cohort,
	TestResult,
	TestStudent,
	cleanupTestResult,
	createTestCohort,
	createTestProfile,
	createTestResult,
	createTestStudent,
	createTestUser,
	deleteTestProfile,
	deleteTestUser,
} from "../helpers/cs17";
import { deleteDoc, getList } from "../helpers/frappe";

let cohort: CS17Cohort;
let student: TestStudent;
let result: TestResult;
let teacher: { profile: string; email: string };

function time(page: Page, start: string): Locator {
	return page.getByRole("row", { name: new RegExp(`^${start}`) });
}

async function choose(page: Page, field: string, option: string) {
	await page.getByRole("dialog").getByRole("combobox", { name: field }).click();
	await page.getByRole("option", { name: option, exact: true }).click();
}

test.describe("Timetable", () => {
	test.beforeAll(async ({ request }) => {
		cohort = await createTestCohort(request);
		student = await createTestStudent(request, cohort.name);
		result = await createTestResult(request, {
			cohort: cohort.name,
			student: student.profileName,
		});
		const { name, email } = await createTestUser(request);
		const { name: profile } = await createTestProfile(request, {
			profileType: "Faculty",
			lastName: "Teacher",
			cohort: cohort.name,
			user: name,
		});
		teacher = { profile, email };
	});

	test.afterAll(async ({ request }) => {
		for (const { name } of await getList<{ name: string }>(request, "CS17 Timetable", {
			filters: { cohort: cohort.name },
		})) {
			await deleteDoc(request, "CS17 Timetable", name);
		}
		for (const { name } of await getList<{ name: string }>(request, "CS17 Exam", {
			filters: { cohort: cohort.name, exam_name: "Q1" },
		})) {
			await deleteDoc(request, "CS17 Exam", name);
		}
		await cleanupTestResult(request, result);
		await deleteTestProfile(request, student.profileName);
		await deleteTestUser(request, student.email);
		await deleteTestProfile(request, teacher.profile);
		await deleteTestUser(request, teacher.email);
		await deleteDoc(request, "CS17 Cohort", cohort.name);
	});

	test("faculty edit it and students only see it", async ({ page, browser }) => {
		await page.goto("/dashboard/faculty/calendar");
		const picker = page.getByRole("combobox", { name: "Cohort" });
		await expect(
			page.getByText(/No classes for Q\d yet/).or(page.locator("table"))
		).toBeVisible();
		if (await picker.isVisible()) {
			await picker.click();
			await page.getByRole("option", { name: cohort.name, exact: true }).click();
		}

		// The cohort starts in January 2026, so Q1 is January to March.
		await page.getByRole("radio", { name: "Q1" }).click();
		await expect(page.getByText("No classes for Q1 yet")).toBeVisible();

		await test.step("set the class times", async () => {
			await page.getByRole("button", { name: "Set class times" }).click();
			await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
			await expect(
				page.getByRole("rowheader", { name: "11:30 AM – 1:00 PM" })
			).toBeVisible();
			await expect(page.getByRole("cell", { name: "Break · 1:00 – 3:00 PM" })).toBeVisible();
			await expect(page.getByRole("dialog")).toBeHidden();
		});

		await test.step("add a class", async () => {
			await page.getByRole("button", { name: "Add a class on Monday, 10:00" }).click();
			const dialog = page.getByRole("dialog");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog.getByText("Subject is required.")).toBeVisible();
			await dialog.getByLabel("Subject").fill("English");
			await dialog.getByLabel("Sub-heading").fill("Grammar");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(
				time(page, "10:00").getByRole("button", { name: /English.*Grammar/ })
			).toBeVisible();
			await expect(dialog).toBeHidden();
		});

		await test.step("add a class over two class times", async () => {
			await page.getByRole("button", { name: "Add a class on Saturday, 11:30" }).click();
			await page.getByRole("dialog").getByLabel("Subject").fill("Activity");
			await choose(page, "Ends", "5:00 PM");
			await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
			await expect(
				time(page, "11:30").getByRole("cell", { name: "Activity" })
			).toHaveAttribute("rowspan", "3");
			await expect(page.getByRole("dialog")).toBeHidden();
		});

		await test.step("add the topics of a month", async () => {
			await page.getByRole("button", { name: /English.*Grammar/ }).click();
			await choose(page, "Teacher", "E2E Teacher");
			await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
			await expect(page.getByRole("dialog")).toBeHidden();
			await page.getByRole("radio", { name: "March" }).click();
			await expect(page.getByText("No topics yet")).toBeVisible();
			await page.getByRole("button", { name: "Edit topics" }).click();
			const dialog = page.getByRole("dialog", { name: "Topics in March 2026" });
			await dialog.getByLabel("English").fill("Emails\nReports");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(page.getByRole("listitem").filter({ hasText: "Reports" })).toBeVisible();
			await expect(dialog).toBeHidden();
		});

		await test.step("set the date of an exam subject", async () => {
			await expect(page.getByText("No exams this month")).toBeVisible();
			await page.getByRole("button", { name: "Edit exams" }).click();
			const dialog = page.getByRole("dialog", { name: "Exams in March 2026" });
			await choose(page, "Exam", result.examName);
			await dialog.getByLabel("Subject 1", { exact: true }).click();
			await page.getByRole("option", { name: result.subjectName }).click();
			await dialog.getByPlaceholder("Date").fill("17 Mar 2026");
			await dialog.getByPlaceholder("Date").press("Enter");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog).toBeHidden();
			const exam = page.getByRole("listitem").filter({ hasText: result.subjectName });
			await expect(exam).toContainText("17");
			await expect(exam).toContainText(result.examName);
		});

		await test.step("create the exam of a quarter without one", async () => {
			await page.getByRole("radio", { name: "January" }).click();
			await page.getByRole("button", { name: "Edit exams" }).click();
			const dialog = page.getByRole("dialog", { name: "Exams in January 2026" });
			await expect(dialog.getByRole("combobox", { name: "Exam" })).toContainText("Q1 (new)");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog.getByText("Add at least one subject.")).toBeVisible();
			await dialog.getByLabel("Subject 1", { exact: true }).click();
			await page.getByRole("option", { name: result.subjectName }).click();
			await dialog.getByPlaceholder("Date").fill("20 Jan 2026");
			await dialog.getByPlaceholder("Date").press("Enter");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog).toBeHidden();
			const exam = page.getByRole("listitem").filter({ hasText: result.subjectName });
			await expect(exam).toContainText("Q1");
			await expect(exam).toContainText("20");
			await page.getByRole("radio", { name: "March" }).click();
		});

		await test.step("add a holiday", async () => {
			await page.getByRole("button", { name: "Edit holidays and Parents' Day" }).click();
			const dialog = page.getByRole("dialog", {
				name: "Holidays / Parents' Day in March 2026",
			});
			await dialog.getByLabel("Name of holiday 1").fill("Holi");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog.getByText("needs a name and a date")).toBeVisible();
			await dialog.getByPlaceholder("From").fill("4 Mar 2026");
			await dialog.getByPlaceholder("From").press("Enter");
			await dialog.getByPlaceholder("To (optional)").fill("6 Mar 2026");
			await dialog.getByPlaceholder("To (optional)").press("Enter");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog).toBeHidden();
			await expect(page.getByRole("listitem").filter({ hasText: "Holi" })).toContainText(
				"4–6"
			);
		});

		await test.step("add two Parents' Days, then remove one", async () => {
			const box = page.getByRole("region", { name: "Holidays / Parents' Day" });
			await expect(box).toContainText("Parents' Day not decided for March");
			await box.getByRole("button", { name: "Edit holidays and Parents' Day" }).click();
			const dialog = page.getByRole("dialog", { name: "Parents' Day in March 2026" });
			const dates = dialog.getByPlaceholder("Date");
			await dialog.getByRole("button", { name: "Add Parents' Day" }).click();
			await dates.fill("28 Mar 2026");
			await dates.press("Enter");
			await dialog.getByRole("button", { name: "Add Parents' Day" }).click();
			await dates.nth(1).fill("1 Mar 2026");
			await dates.nth(1).press("Enter");
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog).toBeHidden();
			const rows = box.getByRole("listitem");
			await expect(rows).toHaveText([/^1\s*Sun.*Parents' Day/, /Holi/, /^28.*Parents' Day/]);
			await box.getByRole("button", { name: "Edit holidays and Parents' Day" }).click();
			await dialog.getByRole("button", { name: "Remove Parents' Day 2" }).click();
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(dialog).toBeHidden();
			await expect(rows).toHaveText([/Parents' Day/, /Holi/]);
		});

		await test.step("another quarter has its own timetable and months", async () => {
			await page.getByRole("radio", { name: "Q2" }).click();
			await expect(page.getByText("No classes for Q2 yet")).toBeVisible();
			await expect(page.getByRole("radio", { name: "April" })).toBeVisible();
			await page.getByRole("button", { name: "Copy from" }).click();
			await page.getByRole("menuitem", { name: "Q1" }).click();
			await expect(page.getByText("No classes for Q2 yet")).toBeVisible();
			await page.getByRole("button", { name: "Copy", exact: true }).click();
			await expect(time(page, "10:00")).toContainText("English");
			await expect(time(page, "11:30")).toContainText("Activity");
			await expect(page.getByText("No topics yet")).toBeVisible();
			await expect(page.getByRole("button", { name: "Copy from" })).toHaveCount(0);
			await page.getByRole("button", { name: "Clear" }).click();
			const dialog = page.getByRole("dialog").or(page.getByRole("alertdialog"));
			await expect(dialog).toContainText("all 2 classes");
			await dialog.getByRole("button", { name: "Clear" }).click();
			await expect(page.getByRole("button", { name: "Copy from" })).toBeVisible();
			await expect(page.locator("table").getByText("English")).toHaveCount(0);
			await expect(dialog).toBeHidden();
			await page.getByRole("radio", { name: "Q1" }).click();
			await expect(time(page, "10:00")).toContainText("English");
		});

		await test.step("the student sees it without any way to edit", async () => {
			const context = await browser.newContext({ storageState: undefined });
			await context.request.post("/api/method/login", {
				form: { usr: student.email, pwd: student.password },
			});
			const studentPage = await context.newPage();
			// The old address still works.
			await studentPage.goto("/dashboard/timetable");
			await expect(studentPage).toHaveURL(/\/dashboard\/calendar$/);
			await studentPage.getByRole("radio", { name: "Q1" }).click();
			await expect(time(studentPage, "10:00")).toContainText("English");
			await expect(time(studentPage, "11:30")).toContainText("Activity");
			await studentPage.getByRole("radio", { name: "March" }).click();
			await expect(
				studentPage.getByRole("listitem").filter({ hasText: "Reports" })
			).toBeVisible();
			await expect(studentPage.getByRole("button", { name: "Edit topics" })).toHaveCount(0);
			await expect(studentPage.getByText(result.subjectName)).toBeVisible();
			await expect(studentPage.getByRole("button", { name: "Edit exams" })).toHaveCount(0);
			await expect(studentPage.getByText("Holi", { exact: true })).toBeVisible();
			await expect(
				studentPage.getByRole("button", { name: "Edit holidays and Parents' Day" })
			).toHaveCount(0);
			await expect(studentPage.getByText("Parents' Day", { exact: true })).toBeVisible();
			await studentPage.getByRole("radio", { name: "February" }).click();
			await expect(
				studentPage.getByText("Parents' Day not decided for February")
			).toBeVisible();
			await expect(studentPage.locator("table button")).toHaveCount(0);
			await expect(studentPage.getByRole("button", { name: "Edit times" })).toHaveCount(0);
			await context.close();
		});

		await test.step("a break month moves the rest of the quarter", async () => {
			await page.getByRole("button", { name: "Breaks" }).click();
			await page.getByRole("dialog").getByRole("button", { name: "Add month" }).click();
			await choose(page, "Break month 1", "February 2026");
			await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
			await expect(page.getByRole("dialog")).toBeHidden();
			const months = page.getByRole("radiogroup", { name: "Month" }).getByRole("radio");
			await expect(months).toHaveText(["January", "March", "April"]);
			await page.getByRole("radio", { name: "Q2" }).click();
			await expect(months).toHaveText(["May", "June", "July"]);
			await page.getByRole("radio", { name: "Q1" }).click();
		});

		await test.step("a removed time warns, then takes its class with it", async () => {
			await page.getByRole("button", { name: "Edit times" }).click();
			const dialog = page.getByRole("dialog");
			await dialog.getByRole("button", { name: "Remove class time 1" }).click();
			await expect(dialog.getByText("Saving also deletes 1 class")).toBeVisible();
			await dialog.getByRole("button", { name: "Save" }).click();
			await expect(page.locator("table").getByText("English")).toHaveCount(0);
			await expect(dialog).toBeHidden();
		});

		await test.step("delete a class", async () => {
			await page.getByRole("button", { name: "Activity" }).click();
			await page.getByRole("dialog").getByRole("button", { name: "Delete" }).click();
			await expect(
				page.getByRole("button", { name: "Add a class on Saturday, 11:30" })
			).toHaveCount(1);
		});
	});
});
