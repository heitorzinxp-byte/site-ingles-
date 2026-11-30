import type { SessionStatus } from "./session";

export type GateDecision = "pass" | "login" | "unauthorized" | "unavailable" | "sign-out";

/** What the middleware does with a request, given the session status. */
export function gateDecision(status: SessionStatus, req: { api: boolean; hasAuthCookie: boolean }): GateDecision {
  switch (status) {
    case "allowed":
      return "pass";
    case "forbidden":
      return "sign-out";
    case "unreachable":
      if (!req.hasAuthCookie) return req.api ? "unauthorized" : "login";
      return req.api ? "unavailable" : "pass";
    default:
      return req.api ? "unauthorized" : "login";
  }
}
