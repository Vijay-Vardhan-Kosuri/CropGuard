import { test, expect } from "@playwright/test";

test("read-only auditor can view audit logs but cannot see farm mutation forms", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Auditor" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Audit Logs" }).click();
  await expect(page.getByText(/Immutable security/i)).toBeVisible();
  await page.getByRole("link", { name: "Farms & Crops" }).click();
  await expect(page.getByRole("button", { name: "Add Farm" })).toHaveCount(0);
});
