"use client";
import { useState } from "react";
import { playLine } from "@/client/voice";
import { markVocab } from "@/domain/episode/vocab";
import type { VocabItem } from "@/domain/episode/types";
import { WORD_PROPS, useWords } from "./words";

/**
 * An English line where every word can be tapped: the episode's new words show their meaning, any word can be
 * marked as "não sei" for review, and words naming an object open its drawing.
 */
export function LineText({ text, vocab, pt = "", ep = 0 }: { text: string; vocab: VocabItem[]; pt?: string; ep?: number }) {
  const [open, setOpen] = useState<string | null>(null);
  const words = useWords();
  let n = 0;
  return (
    <>
      {markVocab(text, vocab).map((p, i) => {
        const tokens = p.item ? [p.text] : p.text.split(/([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’-]*)/);
        return tokens.map((tok, j) => {
          const isWord = p.item || /^[A-Za-zÀ-ÿ]/.test(tok);
          if (!isWord) return <span key={`${i}-${j}`}>{tok}</span>;
          const id = `${n++}`;
          const clean = tok.replace(/[’]/g, "'");
          const key = clean.toLowerCase().replace(/'s$/, "");
          const prop = WORD_PROPS[key] ?? WORD_PROPS[key.replace(/s$/, "")];
          const marked = words?.isMarked(p.item ? p.item.term : clean) ?? false;
          const isOpen = open === id;
          return (
            <span key={`${i}-${j}`} className="word-wrap">
              <button
                type="button"
                className={`${p.item ? "vocab" : "word"}${marked ? " word--marked" : ""}${prop ? " word--prop" : ""}`}
                aria-expanded={isOpen}
                onClick={() => setOpen(isOpen ? null : id)}
              >
                {tok}
              </button>
              {isOpen && (
                <span className="vocab__tip word__tip" role="dialog" aria-label={`Palavra: ${tok}`}>
                  {p.item && <span className="word__pt">{p.item.pt}</span>}
                  <span className="word__actions">
                    <button type="button" onClick={() => void playLine(0, "bento", p.item ? p.item.term : clean)}>Ouvir</button>
                    {words && (
                      <button type="button" onClick={() => { words.toggle({ en: p.item ? p.item.term : clean, line: text, linePt: pt, pt: p.item?.pt, ep }); setOpen(null); }}>
                        {marked ? "Tirar da revisão" : "Não sei essa"}
                      </button>
                    )}
                    {prop && words && <button type="button" onClick={() => { words.showProp(prop); setOpen(null); }}>Ver o objeto</button>}
                  </span>
                </span>
              )}
            </span>
          );
        });
      })}
    </>
  );
}
