/**
 * Words the learner marks as unknown, reviewed between tasks with a small spaced-repetition schedule
 * (simplified SM-2, counted in answered questions instead of days). A word is retired once it is
 * recalled three times in a row at growing gaps: then it is learned and never asked again.
 */
export type Word = {
  key: string;
  en: string;
  line: string;
  linePt: string;
  /** Known meaning (episode vocabulary); without it the check is a recall with the sentence's translation. */
  pt?: string;
  ep: number;
  ef: number;
  gap: number;
  due: number;
  streak: number;
  learned: boolean;
  added: number;
};
export type WordBook = { words: Record<string, Word>; answered: number; lastCheck: number };

export const EMPTY_BOOK: WordBook = { words: {}, answered: 0, lastCheck: -99 };
/** At most one check every this many answered questions, so reviews never pile up. */
export const MIN_SPACING = 2;
export const LEARNED_STREAK = 3;

export const keyOf = (w: string) => w.toLowerCase().replace(/[^a-z0-9'-]/g, "");

export function mark(book: WordBook, w: Omit<Word, "key" | "ef" | "gap" | "due" | "streak" | "learned" | "added">): WordBook {
  const key = keyOf(w.en);
  if (!key || book.words[key]) return book;
  return { ...book, words: { ...book.words, [key]: { ...w, key, ef: 2.5, gap: 2, due: book.answered + 2, streak: 0, learned: false, added: Date.now() } } };
}

export function unmark(book: WordBook, en: string): WordBook {
  const words = { ...book.words };
  delete words[keyOf(en)];
  return { ...book, words };
}

/** Counts an answered task. */
export const answered = (book: WordBook): WordBook => ({ ...book, answered: book.answered + 1 });

/** The word to check now, if any: due, not learned, most overdue first, and not too soon after the last check. */
export function dueWord(book: WordBook): Word | null {
  if (book.answered - book.lastCheck < MIN_SPACING) return null;
  const due = Object.values(book.words).filter((w) => !w.learned && w.due <= book.answered);
  due.sort((a, b) => a.due - b.due);
  return due[0] ?? null;
}

/** Records a check. Right: the gap grows (2 → 5 → 12 questions). Wrong: back to soon, a bit harder. */
export function grade(book: WordBook, key: string, ok: boolean): WordBook {
  const w = book.words[key];
  if (!w) return book;
  const next: Word = ok
    ? { ...w, streak: w.streak + 1, gap: Math.max(2, Math.round(w.gap * w.ef)), learned: w.streak + 1 >= LEARNED_STREAK }
    : { ...w, streak: 0, gap: 1, ef: Math.max(1.3, w.ef - 0.2) };
  next.due = book.answered + next.gap;
  return { ...book, lastCheck: book.answered, words: { ...book.words, [key]: next } };
}

/** Three meanings to choose from: the right one and two others from the vocabulary. */
export function options(w: Word, pool: string[]): string[] {
  if (!w.pt) return [];
  const others = pool.filter((p) => p !== w.pt);
  const pick = (i: number) => others[(w.key.length * 7 + i * 13) % Math.max(1, others.length)];
  const set = [...new Set([w.pt, pick(0), pick(1), pick(2)].filter(Boolean))].slice(0, 3);
  return set.sort((a, b) => ((a.length * 31 + w.key.length) % 7) - ((b.length * 31 + w.key.length) % 7));
}
