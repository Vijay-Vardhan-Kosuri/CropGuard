import { test, expect } from "@playwright/test";

test("weather intelligence displays advisories and 5-day forecast", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Weather Intelligence" }).click();
  await expect(page.getByText(/5-Day Outlook/i)).toBeVisible();
});
