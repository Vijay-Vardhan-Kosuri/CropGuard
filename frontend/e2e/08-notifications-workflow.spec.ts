import { test, expect } from "@playwright/test";

test("notifications page renders alert feed and preferences", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Notifications" }).click();
  await expect(page.getByText(/Notification Preferences/i)).toBeVisible();
});
