import { test, expect } from "@playwright/test";

test("super admin can access Users & RBAC and Audit Logs", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Super Admin" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Users & RBAC" }).click();
  await expect(page.getByText(/8-tier RBAC/i)).toBeVisible();
  await page.getByRole("link", { name: "Audit Logs" }).click();
  await expect(page.getByText(/Audit Logs/i).first()).toBeVisible();
});
