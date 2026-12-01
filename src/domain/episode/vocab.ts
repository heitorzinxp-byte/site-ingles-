import type { VocabItem } from "./types";

export type Piece = { text: string; item?: VocabItem };

/** Splits a line into plain text and episode words, longest terms first, whole words only. */
export function markVocab(text: string, vocab: VocabItem[]): Piece[] {
  const items = [...vocab].sort((a, b) => b.term.length - a.term.length);
  if (!items.length) return [{ text }];
  const escaped = items.map((v) => v.term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const re = new RegExp(`\\b(${escaped.join("|")})(?![a-z])`, "gi");
  const out: Piece[] = [];
  let last = 0;
  for (const m of text.matchAll(re)) {
    const at = m.index ?? 0;
    if (at > last) out.push({ text: text.slice(last, at) });
    const item = items.find((v) => v.term.toLowerCase() === m[0].toLowerCase());
    out.push({ text: m[0], item });
    last = at + m[0].length;
  }
  if (last < text.length) out.push({ text: text.slice(last) });
  return out;
}
