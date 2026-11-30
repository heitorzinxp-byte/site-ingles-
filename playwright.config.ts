import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  expect: { timeout: 20_000 },
  use: { baseURL: "http://localhost:3100" },
  projects: [
    { name: "app", testIgnore: /auth\.spec\.ts/, use: { baseURL: "http://localhost:3100" } },
    { name: "auth", testMatch: /auth\.spec\.ts/, use: { baseURL: "http://localhost:3101" } },
  ],
  webServer: [
    { command: "USE_FAKE_DATA=1 npx next dev -p 3100", url: "http://localhost:3100", reuseExistingServer: true, timeout: 120_000 },
    {
      command:
        "NEXT_DIST_DIR=.next-e2e-auth NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:9 NEXT_PUBLIC_SUPABASE_ANON_KEY=test ALLOWED_EMAIL=eu@exemplo.com npx next dev -p 3101",
      url: "http://localhost:3101",
      reuseExistingServer: true,
      timeout: 120_000,
    },
  ],
});
