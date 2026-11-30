import { act, fireEvent, render, screen } from "@testing-library/react";
import { DayProgress } from "./DayProgress";

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-11-30T15:00:00Z"));
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "visible" });
  localStorage.clear();
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 204 })));
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

it("keeps counting while you study, also after the time was sent to the server", async () => {
  render(<DayProgress day="2026-11-30" todaySeconds={1500} best={3} />);
  expect(screen.getByText("hoje: 25 de 60 min")).toBeInTheDocument();
  for (let i = 0; i < 4; i++) {
    fireEvent.pointerDown(window);
    await act(() => vi.advanceTimersByTimeAsync(30_000));
  }
  expect(screen.getByText("hoje: 27 de 60 min")).toBeInTheDocument();
});

it("after midnight it shows only the new day's time", async () => {
  vi.setSystemTime(new Date("2026-12-01T02:59:00Z")); // 23:59 in São Paulo
  render(<DayProgress day="2026-11-30" todaySeconds={1500} best={3} />);
  for (let i = 0; i < 4; i++) {
    fireEvent.pointerDown(window);
    await act(() => vi.advanceTimersByTimeAsync(30_000));
  }
  expect(screen.getByText("hoje: 1 de 60 min")).toBeInTheDocument();
});
