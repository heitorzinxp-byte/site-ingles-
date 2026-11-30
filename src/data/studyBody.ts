export type StudyEntry = { day: string; seconds: number };

export const MAX_SECONDS_PER_ENTRY = 300;
const DAY = /^\d{4}-\d{2}-\d{2}$/;

/** Validates a POST /api/study body and merges entries by day; null when invalid. */
export function parseStudyBody(body: unknown): StudyEntry[] | null {
  if (!body || typeof body !== "object" || !Array.isArray((body as { entries?: unknown }).entries)) return null;
  const merged = new Map<string, number>();
  for (const e of (body as { entries: unknown[] }).entries) {
    if (!e || typeof e !== "object") return null;
    const { day, seconds } = e as { day?: unknown; seconds?: unknown };
    if (typeof day !== "string" || !DAY.test(day)) return null;
    if (typeof seconds !== "number" || !Number.isInteger(seconds) || seconds < 1 || seconds > MAX_SECONDS_PER_ENTRY) return null;
    merged.set(day, (merged.get(day) ?? 0) + seconds);
  }
  return [...merged.entries()].map(([day, seconds]) => ({ day, seconds }));
}
