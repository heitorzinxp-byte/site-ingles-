import { createFakeStudyRepo } from "./fakeStudyRepo";

it("concurrent additions on the same day are summed, not overwritten", async () => {
  const repo = createFakeStudyRepo();
  await Promise.all([repo.addSeconds("2026-11-30", 30), repo.addSeconds("2026-11-30", 45)]);
  expect(await repo.getDayTotals("2026-11-01")).toEqual([{ day: "2026-11-30", seconds: 75 }]);
});

it("only returns days since the given day, oldest first", async () => {
  const repo = createFakeStudyRepo();
  await repo.addSeconds("2026-10-01", 100);
  await repo.addSeconds("2026-11-29", 200);
  await repo.addSeconds("2026-11-28", 50);
  expect(await repo.getDayTotals("2026-11-01")).toEqual([
    { day: "2026-11-28", seconds: 50 },
    { day: "2026-11-29", seconds: 200 },
  ]);
});

it("caps a single addition at 300s, like the database function", async () => {
  const repo = createFakeStudyRepo();
  await repo.addSeconds("2026-11-30", 999);
  expect(await repo.getDayTotals("2026-11-30")).toEqual([{ day: "2026-11-30", seconds: 300 }]);
});
