import * as fs from "fs";
import { test, expect } from "@playwright/test";
import { createDoc, deleteDoc } from "../helpers/frappe";

const ROCKET = Buffer.from(
	"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
	"base64"
);

test.describe("Web projects", () => {
	let project: string;

	test.beforeEach(async ({ page, request }) => {
		const { profileName } = JSON.parse(
			fs.readFileSync("e2e/.auth/student-info.json", "utf-8")
		);
		({ name: project } = await createDoc<{ name: string }>(request, "CS17 Project", {
			project_title: "Annual Day website",
			project_type: "Web",
			profile: profileName,
		}));
		await page.goto(`/dashboard/projects/${project}/web`);
	});

	test.afterEach(async ({ request }) => {
		await deleteDoc(request, "CS17 Project", project);
	});

	test("shows the page while it is written and keeps it", async ({ page }) => {
		await page.locator(".cm-content").click();
		await page.keyboard.type("<h1>Annual Day");
		const heading = page.frameLocator("iframe").getByRole("heading", { name: "Annual Day" });
		await expect(heading).toBeVisible();
		await expect(page.getByText("Saved", { exact: true })).toBeVisible();

		await page.reload();
		await expect(heading).toBeVisible();
	});

	test("shows uploaded files as a page and names a missing image", async ({ page }) => {
		await page.getByLabel("Upload files").setInputFiles([
			{
				name: "index.html",
				mimeType: "text/html",
				buffer: Buffer.from(
					'<link rel="stylesheet" href="style.css"><h1>Annual Day</h1><img src="rocket.png" alt="Rocket"><img src="poster.png" alt="Poster">'
				),
			},
			{
				name: "style.css",
				mimeType: "text/css",
				buffer: Buffer.from("h1 { color: rgb(0, 128, 128); }"),
			},
			{ name: "rocket.png", mimeType: "image/png", buffer: ROCKET },
		]);

		const preview = page.frameLocator("iframe");
		await expect(preview.getByRole("heading", { name: "Annual Day" })).toHaveCSS(
			"color",
			"rgb(0, 128, 128)"
		);
		await expect(preview.getByRole("img", { name: "Rocket" })).toHaveJSProperty(
			"naturalWidth",
			1
		);
		await expect(page.getByText("poster.png is not in the files")).toBeVisible();
		await expect(page.locator(".cm-content")).toContainText("Annual Day");
	});

	test("shows the page in full screen", async ({ page }) => {
		await page.locator(".cm-content").click();
		await page.keyboard.type("<h1>Annual Day");
		await page.getByRole("button", { name: "Full screen" }).click();
		await expect(page.locator("iframe:fullscreen")).toBeVisible();
		await expect(
			page.frameLocator("iframe").getByRole("heading", { name: "Annual Day" })
		).toBeVisible();
	});

	test("does not run a script from the page", async ({ page }) => {
		await page.getByLabel("Upload files").setInputFiles({
			name: "index.html",
			mimeType: "text/html",
			buffer: Buffer.from(
				'<h1>Annual Day</h1><script>document.body.textContent = "changed"</script><img src="data:," onerror="document.body.textContent = 1">'
			),
		});

		await expect(page.getByText("JavaScript does not run here")).toBeVisible();
		await expect(
			page.frameLocator("iframe").getByRole("heading", { name: "Annual Day" })
		).toBeVisible();
	});
});
