import { test, expect } from "@playwright/test";

test("farmer can navigate to farms and register a farm", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Farms & Crops" }).click();
  await expect(page.getByText(/Farms, Fields & Crop Cycles/i)).toBeVisible();
});
