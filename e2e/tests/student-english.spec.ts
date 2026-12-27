import { expect, Page, test } from "@playwright/test";

async function openEnglish(page: Page, state: string) {
	await page.route(/english_call\.get_my_english/, (route) =>
		route.fulfill({
			json: {
				data: {
					state,
					opens_at: "6:00 PM",
					closes_at: "7:00 PM",
					max_minutes: 4,
					scenario: {
						name: "The lost charger",
						title: "The lost charger",
						character: "Oscar",
						story: [
							{ role: null, text: "Ravi has an exam at ten o'clock." },
							{ role: "Ravi", text: "Where is my charger?" },
						],
						scene: { role: "Ravi", student_role: "Ravi's friend", look: "Fox" },
						has_audio: false,
					},
					calls: [],
					progress: { calls: 0, minutes: 0, phrases: 0, sentences: 0 },
				},
			},
		})
	);
	await page.goto("/dashboard/english");
}

test.describe("English call", () => {
	test("shows the story and the tutor who takes the call that day", async ({ page }) => {
		await openEnglish(page, "open");

		await expect(page.getByText("Ravi has an exam at ten o'clock.")).toBeVisible();
		await expect(page.getByText("Ravi", { exact: true })).toBeVisible();
		await expect(page.getByText("Where is my charger?")).toBeVisible();
		await expect(page.getByText("Oscar is an AI, not a person.")).toBeVisible();
		await expect(page.getByRole("button", { name: "Call Oscar" })).toBeEnabled();
	});

	test("says when calls are open and offers none before that", async ({ page }) => {
		await openEnglish(page, "closed");

		await expect(page.getByText("Calls are open from 6:00 PM to 7:00 PM.")).toBeVisible();
		await expect(page.getByRole("button", { name: /^Call/ })).toHaveCount(0);
	});
});
