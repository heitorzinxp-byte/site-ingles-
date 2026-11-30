import { tick } from "./activeTime";

const t0 = Date.parse("2026-11-30T15:00:00Z");

it("counts time while visible and recently active", () => {
  const r = tick({ lastTick: t0, lastInteraction: t0, visible: true }, t0 + 30_000);
  expect(r.earned).toEqual([{ day: "2026-11-30", seconds: 30 }]);
  expect(r.state.lastTick).toBe(t0 + 30_000);
});

it("stops counting after 120s without interaction (tab left open overnight)", () => {
  const r = tick({ lastTick: t0, lastInteraction: t0, visible: true }, t0 + 8 * 3600_000);
  expect(r.earned).toEqual([{ day: "2026-11-30", seconds: 120 }]);
});

it("does not count while hidden", () => {
  const r = tick({ lastTick: t0, lastInteraction: t0, visible: false }, t0 + 30_000);
  expect(r.earned).toEqual([]);
});

it("splits seconds across São Paulo midnight", () => {
  const m = Date.parse("2026-12-01T02:59:40Z"); // 23:59:40 SP
  const r = tick({ lastTick: m, lastInteraction: m + 30_000, visible: true }, m + 30_000);
  expect(r.earned).toEqual([
    { day: "2026-11-30", seconds: 20 },
    { day: "2026-12-01", seconds: 10 },
  ]);
});

it("does not lose time to rounding when ticks arrive slightly under 1s apart", () => {
  let state = { lastTick: t0 + 500, lastInteraction: t0, visible: true };
  let total = 0;
  for (let i = 1; i <= 100; i++) {
    const r = tick(state, t0 + 500 + i * 998);
    state = r.state;
    total += r.earned.reduce((s, e) => s + e.seconds, 0);
  }
  expect(total).toBe(Math.floor((t0 + 500 + 100 * 998) / 1000) - Math.floor((t0 + 500) / 1000));
});
