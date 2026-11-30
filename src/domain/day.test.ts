import { toStudyDay, addDays } from "./day";

it("uses São Paulo time: 23:30 SP is still the previous day", () => {
  expect(toStudyDay(new Date("2026-12-01T02:30:00Z"))).toBe("2026-11-30");
});
it("midnight in São Paulo starts the new day", () => {
  expect(toStudyDay(new Date("2026-12-01T03:00:00Z"))).toBe("2026-12-01");
});
it("adds days across the year boundary", () => {
  expect(addDays("2026-12-31", 1)).toBe("2027-01-01");
  expect(addDays("2026-03-01", -1)).toBe("2026-02-28");
});
