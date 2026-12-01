"use client";
import { useState } from "react";
import { markVocab } from "@/domain/episode/vocab";
import type { VocabItem } from "@/domain/episode/types";

/** An English line with the episode's new words underlined; tapping one shows its meaning. */
export function LineText({ text, vocab }: { text: string; vocab: VocabItem[] }) {
  const [open, setOpen] = useState<string | null>(null);
  return (
    <>
      {markVocab(text, vocab).map((p, i) =>
        p.item ? (
          <button
            key={i}
            type="button"
            className="vocab"
            aria-expanded={open === `${i}`}
            onClick={() => setOpen(open === `${i}` ? null : `${i}`)}
          >
            {p.text}
            {open === `${i}` && <span className="vocab__tip" role="note">{p.item.pt}</span>}
          </button>
        ) : (
          <span key={i}>{p.text}</span>
        ),
      )}
    </>
  );
}
