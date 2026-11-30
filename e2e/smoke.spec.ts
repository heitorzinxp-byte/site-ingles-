import { test, expect } from "@playwright/test";

test("home loads in Portuguese", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "pt-BR");
});
