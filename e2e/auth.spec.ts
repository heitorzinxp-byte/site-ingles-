import { test, expect } from "@playwright/test";

// This project's server points Supabase at an address where nothing answers (a paused project).

test("logged-out visitor is sent to /entrar", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL(/\/entrar$/);
  await expect(page.getByRole("button", { name: "Me manda o link" })).toBeVisible();
});

test("with Supabase paused, any email gets the same 'paused' explanation", async ({ page }) => {
  for (const email of ["intruso@exemplo.com", "eu@exemplo.com"]) {
    await page.goto("/entrar");
    await page.getByLabel("Seu e-mail").fill(email);
    await page.getByRole("button", { name: "Me manda o link" }).click();
    await expect(page.getByText(/está pausado/)).toBeVisible();
  }
});

test("with a saved session and Supabase paused, Hoje still opens with Bento's offline line", async ({ page, context }) => {
  test.setTimeout(150_000); // first dev compile of / plus two 6s waits for the sleeping server
  const session = {
    access_token: "x.y.z",
    refresh_token: "r",
    expires_at: 1,
    expires_in: 3600,
    token_type: "bearer",
    user: { id: "00000000-0000-4000-8000-000000000000", email: "eu@exemplo.com", aud: "authenticated" },
  };
  await context.addCookies([
    { name: "sb-127-auth-token", value: "base64-" + Buffer.from(JSON.stringify(session)).toString("base64url"), url: "http://localhost:3101" },
  ]);
  await page.goto("/");
  await expect(page).toHaveURL(/localhost:3101\/$/);
  await expect(page.getByText(/internet meio lenta/)).toBeVisible();
});

test("a broken magic link explains to open it in the same browser", async ({ page }) => {
  await page.goto("/auth/callback");
  await expect(page).toHaveURL(/\/entrar\?erro=link$/);
  await expect(page.getByText(/mesmo navegador/)).toBeVisible();
});
