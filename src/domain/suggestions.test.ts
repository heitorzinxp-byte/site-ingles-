import { suggestFreeActivities } from "./suggestions";
import { ACTIVITIES } from "./activities";
import { CAST } from "./cast";

it("returns 3 free activities", () =>
  expect(suggestFreeActivities({ today: "2026-11-30", lastDoneByActivity: {} })).toHaveLength(3));

it("is stable for the same day", () => {
  const a = suggestFreeActivities({ today: "2026-11-30", lastDoneByActivity: {} });
  const b = suggestFreeActivities({ today: "2026-11-30", lastDoneByActivity: {} });
  expect(a.map((x) => x.id)).toEqual(b.map((x) => x.id));
});

it("changes on a different day", () => {
  const a = suggestFreeActivities({ today: "2026-11-30", lastDoneByActivity: {} }).map((x) => x.id);
  const b = suggestFreeActivities({ today: "2026-12-01", lastDoneByActivity: {} }).map((x) => x.id);
  expect(a).not.toEqual(b);
});

it("prefers what was not done for the longest time", () => {
  const recent = Object.fromEntries(
    ACTIVITIES.filter((a) => a.part === "free" && a.id !== "song").map((a) => [a.id, "2026-11-29"]),
  );
  const ids = suggestFreeActivities({
    today: "2026-11-30",
    lastDoneByActivity: { ...recent, song: "2026-10-01" },
  }).map((x) => x.id);
  expect(ids).toContain("song");
});

it("never suggests fixed activities", () =>
  expect(suggestFreeActivities({ today: "2026-11-30", lastDoneByActivity: {} }).every((a) => a.part === "free")).toBe(true));

it("every activity host is a cast member", () =>
  expect(ACTIVITIES.every((a) => a.host in CAST)).toBe(true));
