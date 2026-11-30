import { addDays, toStudyDay } from "@/domain/day";
import { createFakeStudyRepo } from "./fakeStudyRepo";
import type { StudyRepo } from "./studyRepo";

let fake: StudyRepo | null = null;

/** Demo history for development: an 11-day streak up to yesterday. */
function demoSeed(): Record<string, number> {
  const today = toStudyDay(new Date());
  const seed: Record<string, number> = {};
  for (let i = 1; i <= 11; i++) seed[addDays(today, -i)] = 1200 + i * 90;
  return seed;
}

/** The current visitor's study data, or null when nobody is logged in. */
export async function getRepo(): Promise<StudyRepo | null> {
  if (process.env.USE_FAKE_DATA === "1") return (fake ??= createFakeStudyRepo(demoSeed()));

  const { createSupabaseServer } = await import("@/lib/supabase/server");
  const { createSupabaseStudyRepo } = await import("./supabaseStudyRepo");
  const db = await createSupabaseServer();
  const { data } = await db.auth.getUser();
  if (!data.user) return null;
  return createSupabaseStudyRepo(db);
}
