"use client";
import { useState } from "react";
import { playLine } from "@/client/voice";
import { type Word, options } from "@/domain/words";
import { useWords } from "./words";

/**
 * A quick check of a word the learner marked, shown before a task now and then (never twice in a row).
 * With a known meaning it is a pick-one; otherwise the learner recalls, then sees the sentence's translation
 * and says honestly whether they remembered. The answer is never shown before the attempt.
 */
export function WordCheck({ word, pool, onDone }: { word: Word; pool: string[]; onDone: () => void }) {
  const words = useWords();
  const [picked, setPicked] = useState<string | null>(null);
  const [shown, setShown] = useState(false);
  const opts = options(word, pool);
  const finish = (ok: boolean) => {
    words?.check(word.key, ok);
    onDone();
  };
  return (
    <section className="ask wordcheck" aria-labelledby="wc-title">
      <p className="ask__label">Revisão rápida · palavra que você marcou</p>
      <h2 id="wc-title" className="ask__prompt">
        O que quer dizer <span lang="en" className="wordcheck__w">{word.en}</span>?
      </h2>
      <p className="wordcheck__line" lang="en">
        “{word.line}” <button type="button" className="icon-btn" onClick={() => void playLine(word.ep, "bento", word.en)}>Ouvir</button>
      </p>
      {opts.length > 1 ? (
        <>
          <div className="ask__options" role="group" aria-label="Significados">
            {opts.map((o) => (
              <button key={o} type="button" className={`option ${picked && o === word.pt ? "option--right" : ""} ${picked === o && o !== word.pt ? "option--tried" : ""}`} disabled={Boolean(picked)} onClick={() => setPicked(o)}>{o}</button>
            ))}
          </div>
          {picked && (
            <div className="ask__done" role="status">
              <p className="ask__yay">{picked === word.pt ? "Isso! Essa já está ficando sua." : `Quase: ${word.en} = ${word.pt}. Ela volta daqui a pouco.`}</p>
              <button type="button" className="cartoon-btn cartoon-btn--primary" autoFocus onClick={() => finish(picked === word.pt)}>Seguir para a tarefa</button>
            </div>
          )}
        </>
      ) : !shown ? (
        <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => setShown(true)}>Pensei, mostrar a tradução</button>
      ) : (
        <div className="ask__done" role="status">
          <p className="ask__transcript">A frase: {word.linePt}</p>
          <p>Você lembrou o que <b lang="en">{word.en}</b> quer dizer?</p>
          <div className="caption__controls">
            <button type="button" className="cartoon-btn cartoon-btn--primary" onClick={() => finish(true)}>Lembrei</button>
            <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => finish(false)}>Não lembrei</button>
          </div>
        </div>
      )}
    </section>
  );
}
