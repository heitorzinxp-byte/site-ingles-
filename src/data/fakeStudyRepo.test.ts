import { createFakeStudyRepo } from "./fakeStudyRepo";

const A = "11111111-1111-4111-8111-111111111111";
const B = "22222222-2222-4222-8222-222222222222";

it("two batches on the same day are summed", async () => {
  const repo = createFakeStudyRepo();
  await Promise.all([repo.addBatch(A, [{ day: "2026-11-30", seconds: 30 }]), repo.addBatch(B, [{ day: "2026-11-30", seconds: 45 }])]);
  expect(await repo.getDayTotals("2026-11-01")).toEqual([{ day: "2026-11-30", seconds: 75 }]);
});

it("the same batch sent twice counts once", async () => {
  const repo = createFakeStudyRepo();
  expect(await repo.addBatch(A, [{ day: "2026-11-30", seconds: 30 }])).toBe("applied");
  expect(await repo.addBatch(A, [{ day: "2026-11-30", seconds: 30 }])).toBe("duplicate");
  expect(await repo.getDayTotals("2026-11-30")).toEqual([{ day: "2026-11-30", seconds: 30 }]);
});

it("only returns days since the given day, oldest first", async () => {
  const repo = createFakeStudyRepo({ "2026-10-01": 100, "2026-11-29": 200, "2026-11-28": 50 });
  expect(await repo.getDayTotals("2026-11-01")).toEqual([
    { day: "2026-11-28", seconds: 50 },
    { day: "2026-11-29", seconds: 200 },
  ]);
});

it("caps an entry at 300s, like the database function", async () => {
  const repo = createFakeStudyRepo();
  await repo.addBatch(A, [{ day: "2026-11-30", seconds: 999 }]);
  expect(await repo.getDayTotals("2026-11-30")).toEqual([{ day: "2026-11-30", seconds: 300 }]);
});
