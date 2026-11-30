import { gateDecision } from "./gate";

it("lets the owner in", () => expect(gateDecision("allowed", { api: false, hasAuthCookie: true })).toBe("pass"));
it("sends visitors without a session to the login page", () =>
  expect(gateDecision("anonymous", { api: false, hasAuthCookie: false })).toBe("login"));
it("answers 401 to API calls without a session", () =>
  expect(gateDecision("anonymous", { api: true, hasAuthCookie: false })).toBe("unauthorized"));
it("signs out a Supabase user who is not the owner", () =>
  expect(gateDecision("forbidden", { api: false, hasAuthCookie: true })).toBe("sign-out"));
it("server asleep with a saved session: let the page open (it shows Bento's offline line)", () =>
  expect(gateDecision("unreachable", { api: false, hasAuthCookie: true })).toBe("pass"));
it("server asleep with a saved session on the API: 503 so the client keeps its time", () =>
  expect(gateDecision("unreachable", { api: true, hasAuthCookie: true })).toBe("unavailable"));
it("server asleep and no session at all: login page", () =>
  expect(gateDecision("unreachable", { api: false, hasAuthCookie: false })).toBe("login"));
