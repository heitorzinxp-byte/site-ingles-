import { test, expect } from "@playwright/test";

test("today screen at tablet and desktop widths has no horizontal scroll", async ({ page }) => {
  for (const width of [820, 1024, 1280]) {
    await page.setViewportSize({ width, height: 1000 });
    await page.goto("/");
    await expect(page.getByRole("heading", { name: "Estação Varanda" })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  }
});

test("demo streak shows on the greeting", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText(/Dia \d+ seguido|Isso aí|Meta batida/)).toBeVisible();
});
