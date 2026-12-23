import { test, expect } from "@playwright/test";

test("reports page provides CSV and PDF export controls", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Data Analyst" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Reports & Analytics" }).click();
  await expect(page.getByRole("button", { name: /Export CSV/i })).toBeVisible();
  await expect(page.getByRole("button", { name: /Export PDF/i })).toBeVisible();
});
