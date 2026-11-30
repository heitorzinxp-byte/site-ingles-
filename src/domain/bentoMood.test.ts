import { pickBentoMood } from "./bentoMood";

it("MISSED_YOU after 2+ days away", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: "2026-11-27", todaySeconds: 0 })).toBe("MISSED_YOU"));
it("WELCOME after a single day off", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: "2026-11-28", todaySeconds: 0 })).toBe("WELCOME"));
it("WELCOME on a normal day", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: "2026-11-29", todaySeconds: 0 })).toBe("WELCOME"));
it("CHEERING when the 60 min goal is reached", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: "2026-11-30", todaySeconds: 3600 })).toBe("CHEERING"));
it("PROUD once studied today but goal not reached", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: "2026-11-30", todaySeconds: 900 })).toBe("PROUD"));
it("WELCOME for a brand new user", () =>
  expect(pickBentoMood({ today: "2026-11-30", lastStudyDay: null, todaySeconds: 0 })).toBe("WELCOME"));
