// @vitest-environment node
import { POST } from "./route";
import { getRepo } from "@/data/getRepo";

beforeEach(() => vi.stubEnv("USE_FAKE_DATA", "1"));
afterEach(() => vi.unstubAllEnvs());

const req = (body: unknown) =>
  new Request("http://localhost/api/study", { method: "POST", body: JSON.stringify(body), headers: { "content-type": "application/json" } });

it("stores valid entries and answers 204", async () => {
  const res = await POST(req({ entries: [{ day: "2031-01-01", seconds: 30 }] }));
  expect(res.status).toBe(204);
  const totals = await (await getRepo())!.getDayTotals("2031-01-01");
  expect(totals).toEqual([{ day: "2031-01-01", seconds: 30 }]);
});

it("answers 400 for an invalid body", async () => {
  expect((await POST(req({ entries: [{ day: "2031-01-01", seconds: 9999 }] }))).status).toBe(400);
});

it("keeps every second when two full entries of the same day arrive together", async () => {
  const res = await POST(req({ entries: [{ day: "2031-02-01", seconds: 300 }, { day: "2031-02-01", seconds: 300 }] }));
  expect(res.status).toBe(204);
  expect(await (await getRepo())!.getDayTotals("2031-02-01")).toEqual([{ day: "2031-02-01", seconds: 600 }]);
});
