import { computeStreak } from "./streak";

const d = (day: string, seconds = 600) => ({ day, seconds });

it("counts consecutive study days", () =>
  expect(computeStreak([d("2026-11-28"), d("2026-11-29"), d("2026-11-30")], "2026-11-30").current).toBe(3));
it("one missed day does not break the streak", () =>
  expect(computeStreak([d("2026-11-27"), d("2026-11-28"), d("2026-11-30")], "2026-11-30").current).toBe(3));
it("two missed days reset, but best is kept", () => {
  const r = computeStreak([d("2026-11-20"), d("2026-11-21"), d("2026-11-22"), d("2026-11-30")], "2026-11-30");
  expect(r).toEqual({ current: 1, best: 3, studiedToday: true });
});
it("today not studied yet keeps yesterday's streak alive", () =>
  expect(computeStreak([d("2026-11-28"), d("2026-11-29")], "2026-11-30").current).toBe(2));
it("under 60s does not count as a study day", () =>
  expect(computeStreak([d("2026-11-30", 59)], "2026-11-30").studiedToday).toBe(false));
it("empty history is zero", () =>
  expect(computeStreak([], "2026-11-30")).toEqual({ current: 0, best: 0, studiedToday: false }));
it("unsorted input gives the same result", () =>
  expect(computeStreak([d("2026-11-30"), d("2026-11-28"), d("2026-11-29")], "2026-11-30").current).toBe(3));
