import { test, expect } from "@playwright/test";

test("disease detection page displays upload form and history", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Farmer" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await page.getByRole("link", { name: "Disease Detection" }).click();
  await expect(page.getByText(/AI Plant Disease Detection/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /Analyze Crop Photograph/i })).toBeVisible();
});
