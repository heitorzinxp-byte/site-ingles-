import { test, expect } from "@playwright/test";

test("logged-out visitor is sent to /entrar", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL(/\/entrar$/);
  await expect(page.getByRole("button", { name: "Me manda o link" })).toBeVisible();
});

test("any email gets the same neutral message", async ({ page }) => {
  await page.goto("/entrar");
  await page.getByLabel("Seu e-mail").fill("intruso@exemplo.com");
  await page.getByRole("button", { name: "Me manda o link" }).click();
  await expect(page.getByText("Se esse e-mail tiver acesso, o link chega em instantes")).toBeVisible();
});
