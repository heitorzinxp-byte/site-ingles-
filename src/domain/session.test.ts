import { classifySession } from "./session";

const allowed = "eu@exemplo.com";

it("the allowed user is allowed", () =>
  expect(classifySession({ user: { email: "Eu@Exemplo.com" }, error: null }, allowed)).toBe("allowed"));
it("another Supabase user is forbidden", () =>
  expect(classifySession({ user: { email: "intruso@exemplo.com" }, error: null }, allowed)).toBe("forbidden"));
it("no session is anonymous", () =>
  expect(classifySession({ user: null, error: { name: "AuthSessionMissingError", status: 400 } }, allowed)).toBe("anonymous"));
it("a network failure is unreachable, not logged out", () =>
  expect(classifySession({ user: null, error: { name: "AuthRetryableFetchError", status: 0 } }, allowed)).toBe("unreachable"));
it("a 5xx from Supabase is unreachable", () =>
  expect(classifySession({ user: null, error: { name: "AuthApiError", status: 503 } }, allowed)).toBe("unreachable"));
it("a thrown call is unreachable", () => expect(classifySession("threw", allowed)).toBe("unreachable"));
