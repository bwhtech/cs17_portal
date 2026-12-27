import { expect, test } from "@playwright/test";

test("faculty change the hours of the English calls in Settings", async ({ page }) => {
	await page.route(/english_call\.get_call_hours/, (route) =>
		route.fulfill({ json: { data: { opens_at: "18:00", closes_at: "19:00" } } })
	);
	const saves: unknown[] = [];
	await page.route(/english_call\.set_call_hours/, (route) => {
		const hours = route.request().postDataJSON();
		saves.push(hours);
		return route.fulfill({ json: { data: hours } });
	});

	await page.goto("/dashboard");
	await page.locator('[data-slot="sidebar"] button').last().click();
	await page.getByRole("menuitem", { name: "Settings" }).click();
	await page.getByRole("tab", { name: "English calls" }).click();
	const save = page.getByRole("button", { name: "Save" });
	await expect(save).toBeDisabled();
	await page.getByLabel("Closes at").fill("8:30 PM");
	await page.getByLabel("Closes at").press("Enter");
	await save.click();

	await expect(page.getByText("Call hours saved")).toBeVisible();
	expect(saves).toEqual([{ opens_at: "18:00", closes_at: "20:30" }]);
});
