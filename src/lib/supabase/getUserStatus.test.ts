// @vitest-environment node
import { getUserStatus } from "./getUserStatus";

it("gives up after the time limit and reports unreachable", async () => {
  vi.useFakeTimers();
  const never = { auth: { getUser: () => new Promise(() => {}) } };
  const p = getUserStatus(never as never, "eu@exemplo.com", 6000);
  await vi.advanceTimersByTimeAsync(6000);
  await expect(p).resolves.toBe("unreachable");
  vi.useRealTimers();
});

it("classifies a normal answer", async () => {
  const ok = { auth: { getUser: async () => ({ data: { user: { email: "eu@exemplo.com" } }, error: null }) } };
  await expect(getUserStatus(ok as never, "eu@exemplo.com")).resolves.toBe("allowed");
});
