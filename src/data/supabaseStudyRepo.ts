import type { SupabaseClient } from "@supabase/supabase-js";
import type { StudyRepo } from "./studyRepo";

export function createSupabaseStudyRepo(db: SupabaseClient): StudyRepo {
  return {
    async addSeconds(day, seconds) {
      const { error } = await db.rpc("add_study_seconds", { p_day: day, p_seconds: seconds });
      if (error) throw error;
    },
    async getDayTotals(sinceDay) {
      const { data, error } = await db.from("study_days").select("day, seconds").gte("day", sinceDay).order("day");
      if (error) throw error;
      return (data ?? []).map((r) => ({ day: String(r.day), seconds: Number(r.seconds) }));
    },
    async getLastDoneByActivity() {
      const { data, error } = await db.from("activity_log").select("activity_id, day");
      if (error) throw error;
      const out: Record<string, string> = {};
      for (const r of data ?? []) {
        const day = String(r.day);
        if (!out[r.activity_id] || out[r.activity_id] < day) out[r.activity_id] = day;
      }
      return out;
    },
  };
}
