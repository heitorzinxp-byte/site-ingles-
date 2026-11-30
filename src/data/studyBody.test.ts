import { parseStudyBody } from "./studyBody";

const ID = "11111111-1111-4111-8111-111111111111";

it("accepts batches and merges entries by day", () => {
  expect(
    parseStudyBody({ batches: [{ id: ID, entries: [{ day: "2026-11-30", seconds: 30 }, { day: "2026-11-30", seconds: 15 }, { day: "2026-12-01", seconds: 5 }] }] }),
  ).toEqual([{ id: ID, entries: [{ day: "2026-11-30", seconds: 45 }, { day: "2026-12-01", seconds: 5 }] }]);
});

it.each([
  [{ batches: [{ id: ID, entries: [{ day: "2026-11-30", seconds: 0 }] }] }],
  [{ batches: [{ id: ID, entries: [{ day: "2026-11-30", seconds: 301 }] }] }],
  [{ batches: [{ id: ID, entries: [{ day: "2026-11-30", seconds: 1.5 }] }] }],
  [{ batches: [{ id: ID, entries: [{ day: "30/11/2026", seconds: 10 }] }] }],
  [{ batches: [{ id: "not-a-uuid", entries: [{ day: "2026-11-30", seconds: 10 }] }] }],
  [{ batches: "nope" }],
  [{ entries: [{ day: "2026-11-30", seconds: 10 }] }],
  [null],
])("rejects invalid body %j", (body) => {
  expect(parseStudyBody(body)).toBeNull();
});
