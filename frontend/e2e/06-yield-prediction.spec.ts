import { test, expect } from "@playwright/test";

test("yield prediction calculates estimated yield", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Yield Prediction" }).click();
  await page.getByRole("button", { name: /Predict Crop Yield/i }).click();
  await expect(page.getByText(/kg\/ha/i).first()).toBeVisible();
});
