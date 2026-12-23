import { test, expect } from "@playwright/test";

test("agricultural expert can view recommendations queue", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Agronomist" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Recommendations" }).click();
  await expect(page.getByText(/Preventive Recommendations/i)).toBeVisible();
});
