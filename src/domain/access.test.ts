import { isAllowedEmail } from "./access";

it("ignores case and surrounding spaces", () => expect(isAllowedEmail(" Eu@Exemplo.com ", "eu@exemplo.com")).toBe(true));
it("rejects other emails", () => expect(isAllowedEmail("outro@exemplo.com", "eu@exemplo.com")).toBe(false));
it("rejects everything when no email is configured", () => {
  expect(isAllowedEmail("eu@exemplo.com", "")).toBe(false);
  expect(isAllowedEmail("eu@exemplo.com", undefined)).toBe(false);
});
