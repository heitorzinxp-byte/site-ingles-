import { parseStudyBody } from "./studyBody";

it("accepts valid entries and merges them by day", () => {
  expect(
    parseStudyBody({ entries: [{ day: "2026-11-30", seconds: 30 }, { day: "2026-11-30", seconds: 15 }, { day: "2026-12-01", seconds: 5 }] }),
  ).toEqual([
    { day: "2026-11-30", seconds: 45 },
    { day: "2026-12-01", seconds: 5 },
  ]);
});

it.each([
  [{ entries: [{ day: "2026-11-30", seconds: 0 }] }],
  [{ entries: [{ day: "2026-11-30", seconds: 301 }] }],
  [{ entries: [{ day: "2026-11-30", seconds: 1.5 }] }],
  [{ entries: [{ day: "30/11/2026", seconds: 10 }] }],
  [{ entries: "nope" }],
  [null],
])("rejects invalid body %j", (body) => {
  expect(parseStudyBody(body)).toBeNull();
});
