import { addDays, toStudyDay } from "@/domain/day";
import { createFakeStudyRepo } from "./fakeStudyRepo";
import type { StudyRepo } from "./studyRepo";

/** Supabase could not be reached (asleep or offline): not the same as being logged out. */
export class ServerUnreachableError extends Error {
  constructor() {
    super("Supabase unreachable");
  }
}

let fake: StudyRepo | null = null;

/** Demo history for development: an 11-day streak up to yesterday. */
function demoSeed(): Record<string, number> {
  const today = toStudyDay(new Date());
  const seed: Record<string, number> = {};
  for (let i = 1; i <= 11; i++) seed[addDays(today, -i)] = 1200 + i * 90;
  return seed;
}

/**
 * The owner's study data. Null when nobody (or someone else) is logged in;
 * throws ServerUnreachableError when Supabase cannot be reached.
 */
export async function getRepo(): Promise<StudyRepo | null> {
  if (process.env.USE_FAKE_DATA === "1") return (fake ??= createFakeStudyRepo(demoSeed()));

  const { createSupabaseServer } = await import("@/lib/supabase/server");
  const { createSupabaseStudyRepo } = await import("./supabaseStudyRepo");
  const { getUserStatus } = await import("@/lib/supabase/getUserStatus");
  const db = await createSupabaseServer();
  const status = await getUserStatus(db, process.env.ALLOWED_EMAIL);
  if (status === "unreachable") throw new ServerUnreachableError();
  if (status !== "allowed") return null;

  const repo = createSupabaseStudyRepo(db);
  const wrap =
    <A extends unknown[], R>(fn: (...a: A) => Promise<R>) =>
    async (...a: A): Promise<R> => {
      try {
        return await fn(...a);
      } catch (e) {
        if (e && typeof e === "object" && "message" in e && /fetch failed|ECONNREFUSED|ETIMEDOUT|network/i.test(String(e.message))) {
          throw new ServerUnreachableError();
        }
        throw e;
      }
    };
  return { addBatch: wrap(repo.addBatch), getDayTotals: wrap(repo.getDayTotals), getLastDoneByActivity: wrap(repo.getLastDoneByActivity) };
}
