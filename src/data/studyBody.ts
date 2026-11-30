export type StudyEntry = { day: string; seconds: number };
export type StudyBatch = { id: string; entries: StudyEntry[] };

export const MAX_SECONDS_PER_ENTRY = 300;
const DAY = /^\d{4}-\d{2}-\d{2}$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function parseEntries(raw: unknown): StudyEntry[] | null {
  if (!Array.isArray(raw)) return null;
  const merged = new Map<string, number>();
  for (const e of raw) {
    if (!e || typeof e !== "object") return null;
    const { day, seconds } = e as { day?: unknown; seconds?: unknown };
    if (typeof day !== "string" || !DAY.test(day)) return null;
    if (typeof seconds !== "number" || !Number.isInteger(seconds) || seconds < 1 || seconds > MAX_SECONDS_PER_ENTRY) return null;
    merged.set(day, (merged.get(day) ?? 0) + seconds);
  }
  return [...merged.entries()].map(([day, seconds]) => ({ day, seconds }));
}

/** Validates a POST /api/study body `{ batches: [{ id, entries }] }`; null when invalid. */
export function parseStudyBody(body: unknown): StudyBatch[] | null {
  if (!body || typeof body !== "object" || !Array.isArray((body as { batches?: unknown }).batches)) return null;
  const out: StudyBatch[] = [];
  for (const b of (body as { batches: unknown[] }).batches) {
    if (!b || typeof b !== "object") return null;
    const { id, entries } = b as { id?: unknown; entries?: unknown };
    if (typeof id !== "string" || !UUID.test(id)) return null;
    const parsed = parseEntries(entries);
    if (!parsed) return null;
    out.push({ id: id.toLowerCase(), entries: parsed });
  }
  return out;
}
