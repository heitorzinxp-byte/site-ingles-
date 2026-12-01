import type { AcceptRule, Route } from "./types";

export type FreeResult = { ok: true } | { ok: false; reason: "empty" | "portuguese" | "pattern" | "keywords" | "short" };

/** Lowercase, straight quotes, single spaces, no trailing punctuation noise. */
export function normalize(text: string): string {
  return text
    .toLowerCase()
    .replace(/[‘’`´]/g, "'")
    .replace(/[“”]/g, '"')
    .replace(/\s+/g, " ")
    .trim();
}

function words(text: string): string[] {
  return normalize(text).split(/[^a-zà-ú']+/i).filter(Boolean);
}

const PT_MARKERS = new Set(["é", "não", "você", "eu", "uma", "para", "porque", "com", "que", "ele", "ela", "pessoas", "comem", "preciso", "isso", "também"]);
const EN_MARKERS = new Set(["the", "is", "a", "i", "it", "to", "and", "people", "you", "it's", "this", "my", "need", "with", "of", "for", "yes", "can", "am", "have"]);

/** True when the answer reads as Portuguese with no English in it. */
export function looksPortuguese(text: string): boolean {
  const w = words(text);
  const pt = w.filter((x) => PT_MARKERS.has(x)).length;
  const en = w.filter((x) => EN_MARKERS.has(x)).length;
  return pt > 0 && en === 0;
}

function hasTerm(text: string, term: string): boolean {
  const t = normalize(term).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(^|[^a-z])${t}`, "i").test(normalize(text));
}

export function checkFree(text: string, rule: AcceptRule): FreeResult {
  const clean = normalize(text);
  if (!clean) return { ok: false, reason: "empty" };
  if (looksPortuguese(clean)) return { ok: false, reason: "portuguese" };
  if (rule.minWords && words(clean).length < rule.minWords) return { ok: false, reason: "short" };
  if (rule.pattern && !new RegExp(rule.pattern, "i").test(clean)) return { ok: false, reason: "pattern" };
  if (rule.anyOf && !rule.anyOf.some((k) => hasTerm(clean, k))) return { ok: false, reason: "keywords" };
  return { ok: true };
}

/** The rule's keywords that the answer contains, to show what was recognised. */
export function foundTerms(text: string, rule: AcceptRule): string[] {
  return (rule.anyOf ?? []).filter((k) => hasTerm(text, k));
}

/** First route whose keywords appear in the answer, or null. */
export function pickRoute<T extends Route>(text: string, routes: T[] | undefined): T | null {
  return routes?.find((r) => r.anyOf.some((k) => hasTerm(text, k))) ?? null;
}
