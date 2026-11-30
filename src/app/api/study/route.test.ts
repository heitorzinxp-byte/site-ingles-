// @vitest-environment node
import { POST } from "./route";
import { getRepo } from "@/data/getRepo";

beforeEach(() => vi.stubEnv("USE_FAKE_DATA", "1"));
afterEach(() => vi.unstubAllEnvs());

const req = (body: unknown) =>
  new Request("http://localhost/api/study", { method: "POST", body: JSON.stringify(body), headers: { "content-type": "application/json" } });
const batch = (id: string, day: string, seconds: number) => ({ id, entries: [{ day, seconds }] });

it("stores valid batches and answers 204", async () => {
  const res = await POST(req({ batches: [batch("31111111-1111-4111-8111-111111111111", "2031-01-01", 30)] }));
  expect(res.status).toBe(204);
  expect(await (await getRepo())!.getDayTotals("2031-01-01")).toEqual([{ day: "2031-01-01", seconds: 30 }]);
});

it("a resent batch (retry after a lost answer) is counted once", async () => {
  const b = batch("41111111-1111-4111-8111-111111111111", "2031-03-01", 40);
  await POST(req({ batches: [b] }));
  const again = await POST(req({ batches: [b] }));
  expect(again.status).toBe(204);
  expect(await (await getRepo())!.getDayTotals("2031-03-01")).toEqual([{ day: "2031-03-01", seconds: 40 }]);
});

it("answers 400 for an invalid body", async () => {
  expect((await POST(req({ batches: [batch("51111111-1111-4111-8111-111111111111", "2031-01-01", 9999)] }))).status).toBe(400);
});
