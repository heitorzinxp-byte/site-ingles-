import type { SupabaseClient } from "@supabase/supabase-js";
import { classifySession, type SessionStatus } from "@/domain/session";

/** Supabase's own retries can take ~30s when the project is down; never make the page wait that long. */
export const GET_USER_TIMEOUT_MS = 6000;

export async function getUserStatus(
  db: Pick<SupabaseClient, "auth">,
  allowedEmail: string | undefined,
  timeoutMs = GET_USER_TIMEOUT_MS,
): Promise<SessionStatus> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeout = new Promise<"threw">((resolve) => {
    timer = setTimeout(() => resolve("threw"), timeoutMs);
  });
  try {
    const result = await Promise.race([
      db.auth.getUser().then((r) => ({ user: r.data.user, error: r.error })),
      timeout,
    ]);
    return classifySession(result, allowedEmail);
  } catch {
    return classifySession("threw", allowedEmail);
  } finally {
    clearTimeout(timer);
  }
}
