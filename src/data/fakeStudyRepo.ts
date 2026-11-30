import type { StudyRepo } from "./studyRepo";
import { MAX_SECONDS_PER_ENTRY } from "./studyBody";

export function createFakeStudyRepo(seed: Record<string, number> = {}): StudyRepo {
  const days = new Map<string, number>(Object.entries(seed));
  const seen = new Set<string>();
  const lastDone: Record<string, string> = {};
  return {
    async addBatch(batchId, entries) {
      if (seen.has(batchId)) return "duplicate";
      seen.add(batchId);
      for (const { day, seconds } of entries) {
        days.set(day, (days.get(day) ?? 0) + Math.min(Math.max(seconds, 0), MAX_SECONDS_PER_ENTRY));
      }
      return "applied";
    },
    async getDayTotals(sinceDay) {
      return [...days.entries()]
        .filter(([day]) => day >= sinceDay)
        .sort(([a], [b]) => (a < b ? -1 : 1))
        .map(([day, seconds]) => ({ day, seconds }));
    },
    async getLastDoneByActivity() {
      return { ...lastDone };
    },
  };
}
