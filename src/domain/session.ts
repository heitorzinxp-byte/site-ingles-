import { isAllowedEmail } from "./access";

export type SessionStatus = "allowed" | "anonymous" | "forbidden" | "unreachable";

type GetUserResult = {
  user: { email?: string | null } | null;
  error: { name?: string; status?: number } | null;
};

/**
 * What a Supabase getUser() result means for this one-person site.
 * A network failure or a sleeping project is "unreachable", never "logged out":
 * sending the owner to the login form then would lead to a link that never arrives.
 */
export function classifySession(result: GetUserResult | "threw", allowedEmail: string | undefined): SessionStatus {
  if (result === "threw") return "unreachable";
  const { user, error } = result;
  if (user) return isAllowedEmail(user.email ?? "", allowedEmail) ? "allowed" : "forbidden";
  if (error && (error.name === "AuthRetryableFetchError" || error.status === 0 || (error.status ?? 0) >= 500)) return "unreachable";
  return "anonymous";
}
