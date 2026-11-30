// @vitest-environment node
import { isSupabaseAwake } from "./awake";

it("is awake when the auth health endpoint answers 200", async () => {
  const f = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
  expect(await isSupabaseAwake("https://x.supabase.co", "key", f)).toBe(true);
  expect(f.mock.calls[0][0]).toBe("https://x.supabase.co/auth/v1/health");
});
it("is asleep when the request fails or the project answers with an error", async () => {
  expect(await isSupabaseAwake("https://x.supabase.co", "key", vi.fn().mockRejectedValue(new Error("fetch failed")))).toBe(false);
  expect(await isSupabaseAwake("https://x.supabase.co", "key", vi.fn().mockResolvedValue(new Response("", { status: 503 })))).toBe(false);
});
