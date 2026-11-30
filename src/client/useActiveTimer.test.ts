import { renderHook, act, fireEvent } from "@testing-library/react";
import { useActiveTimer, STORAGE_PREFIX } from "./useActiveTimer";

const fetchMock = vi.fn();
let visibility = "visible";

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-11-30T15:00:00Z"));
  visibility = "visible";
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => visibility });
  localStorage.clear();
  fetchMock.mockReset();
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

type Batch = { id: string; entries: { day: string; seconds: number }[] };
const bodies = () => fetchMock.mock.calls.map((c) => JSON.parse(c[1].body) as { batches: Batch[] });
const secondsIn = (b: { batches: Batch[] }) => b.batches.flatMap((x) => x.entries).reduce((s, e) => s + e.seconds, 0);
const ok = () => new Response(null, { status: 204 });
const stored = () =>
  Object.keys(localStorage)
    .filter((k) => k.startsWith(STORAGE_PREFIX))
    .map((k) => JSON.parse(localStorage.getItem(k)!));

it("keeps unsent time when the server is unreachable and resends the same batch later", async () => {
  fetchMock.mockRejectedValueOnce(new Error("offline")).mockResolvedValue(ok());
  renderHook(() => useActiveTimer());
  fireEvent.pointerDown(window);
  await act(() => vi.advanceTimersByTimeAsync(30_000)); // first flush fails
  fireEvent.pointerDown(window);
  await act(() => vi.advanceTimersByTimeAsync(30_000)); // second flush resends it plus the new time
  const [first, second] = bodies();
  expect(second.batches.map((b) => b.id)).toContain(first.batches[0].id);
  expect(secondsIn(second)).toBe(60);
  expect(stored().flatMap((s) => s.outbox)).toEqual([]);
});

it("today's minutes keep growing after successful sends (progress bar is live)", async () => {
  fetchMock.mockResolvedValue(ok());
  const { result } = renderHook(() => useActiveTimer());
  for (let i = 0; i < 4; i++) {
    fireEvent.pointerDown(window);
    await act(() => vi.advanceTimersByTimeAsync(30_000));
  }
  expect(fetchMock).toHaveBeenCalled();
  expect(result.current.earnedToday("2026-11-30")).toBe(120);
});

it("hiding the tab sends with keepalive and keeps the batch until the server confirms", async () => {
  fetchMock.mockRejectedValue(new Error("offline"));
  renderHook(() => useActiveTimer());
  fireEvent.pointerDown(window);
  await act(() => vi.advanceTimersByTimeAsync(10_000));
  visibility = "hidden";
  await act(async () => {
    document.dispatchEvent(new Event("visibilitychange"));
    await vi.advanceTimersByTimeAsync(0);
  });
  const call = fetchMock.mock.calls.at(-1)!;
  expect(call[1].keepalive).toBe(true);
  expect(stored().flatMap((s) => s.outbox).flatMap((b: Batch) => b.entries)).toEqual([{ day: "2026-11-30", seconds: 10 }]);
});

it("does not take the unsent time of another tab that is still open", async () => {
  fetchMock.mockResolvedValue(ok());
  localStorage.setItem(`${STORAGE_PREFIX}other`, JSON.stringify({ heartbeat: Date.now(), open: [{ day: "2026-11-30", seconds: 25 }], outbox: [] }));
  renderHook(() => useActiveTimer());
  await act(() => vi.advanceTimersByTimeAsync(30_000));
  expect(bodies().map(secondsIn).reduce((s, n) => s + n, 0)).toBeLessThanOrEqual(30); // only this tab's own presence
  expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}other`)!).open).toEqual([{ day: "2026-11-30", seconds: 25 }]);
});

it("picks up the unsent time of a tab that was closed, exactly once", async () => {
  fetchMock.mockResolvedValue(ok());
  localStorage.setItem(
    `${STORAGE_PREFIX}closed`,
    JSON.stringify({ heartbeat: Date.now() - 10 * 60_000, open: [{ day: "2026-11-30", seconds: 25 }], outbox: [] }),
  );
  visibility = "hidden"; // this tab earns nothing itself
  renderHook(() => useActiveTimer());
  await act(() => vi.advanceTimersByTimeAsync(30_000));
  expect(bodies().map(secondsIn).reduce((s, n) => s + n, 0)).toBe(25);
  expect(localStorage.getItem(`${STORAGE_PREFIX}closed`)).toBeNull();
  await act(() => vi.advanceTimersByTimeAsync(60_000));
  expect(bodies().map(secondsIn).reduce((s, n) => s + n, 0)).toBe(25);
});
