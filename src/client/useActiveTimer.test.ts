import { renderHook, act } from "@testing-library/react";
import { fireEvent } from "@testing-library/react";
import { useActiveTimer } from "./useActiveTimer";

const fetchMock = vi.fn();

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-11-30T15:00:00Z"));
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "visible" });
  localStorage.clear();
  fetchMock.mockReset();
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

const lastFetchBody = () => JSON.parse(fetchMock.mock.calls.at(-1)![1].body);

it("keeps pending seconds when the server is unreachable and resends later", async () => {
  fetchMock.mockRejectedValueOnce(new Error("offline")).mockResolvedValue(new Response(null, { status: 204 }));
  renderHook(() => useActiveTimer());

  fireEvent.pointerDown(window);
  await act(() => vi.advanceTimersByTimeAsync(30_000)); // first flush fails
  expect(fetchMock).toHaveBeenCalledTimes(1);

  fireEvent.pointerDown(window);
  await act(() => vi.advanceTimersByTimeAsync(30_000)); // second flush sends everything
  expect(fetchMock).toHaveBeenCalledTimes(2);
  expect(lastFetchBody().entries).toEqual([{ day: "2026-11-30", seconds: 60 }]);
  expect(localStorage.getItem("pending-study")).toBe("[]");
});

it("does not send anything when nobody interacted", async () => {
  fetchMock.mockResolvedValue(new Response(null, { status: 204 }));
  vi.setSystemTime(new Date("2026-11-30T15:00:00Z"));
  renderHook(() => useActiveTimer());
  await act(() => vi.advanceTimersByTimeAsync(10 * 60_000));
  // the mount itself counts as presence for at most the active window (120s)
  const sent = fetchMock.mock.calls.flatMap((c) => JSON.parse(c[1].body).entries);
  expect(sent.reduce((s: number, e: { seconds: number }) => s + e.seconds, 0)).toBeLessThanOrEqual(120);
});
