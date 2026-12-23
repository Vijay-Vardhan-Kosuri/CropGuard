import { test, expect } from "@playwright/test";

test("farmer can log in using seeded account and reach dashboard", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await expect(page).toHaveURL(/\/dashboard/);
  await expect(page.getByText(/Farmer Dashboard/i)).toBeVisible();
});
