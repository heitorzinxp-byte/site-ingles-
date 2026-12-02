"use client";
import { useState } from "react";

const words = (s: string): string[] => s.toLowerCase().replace(/[’']/g, "'").match(/[a-z0-9']+/g) ?? [];

/** Score a typed guess against the line: each word of the line found in the guess, in any order. */
export function scoreGuess(guess: string, line: string): { hit: number; total: number; marks: { w: string; ok: boolean }[] } {
  const pool = words(guess);
  const marks = (line.match(/\S+/g) ?? []).map((w) => {
    const key = words(w)[0] ?? "";
    const i = key ? pool.indexOf(key) : -1;
    if (i >= 0) pool.splice(i, 1);
    return { w, ok: !key || i >= 0 };
  });
  const scored = marks.filter((m) => words(m.w).length);
  return { hit: scored.filter((m) => m.ok).length, total: scored.length, marks };
}

/** Listen-first lines: the learner types what they heard, then sees which words they caught. */
export function GuessLine({ text, onReveal }: { text: string; onReveal: () => void }) {
  const [guess, setGuess] = useState("");
  const [result, setResult] = useState<ReturnType<typeof scoreGuess> | null>(null);
  if (result)
    return (
      <div className="guess">
        <p className="caption__en" lang="en">
          {result.marks.map((m, i) => (
            <span key={i} className={m.ok ? "guess__ok" : "guess__miss"}>{m.w} </span>
          ))}
        </p>
        <p className="guess__score">
          {result.hit === result.total ? "Perfeito! Você pegou tudo." : `Você pegou ${result.hit} de ${result.total} palavras. As sublinhadas escaparam.`}
        </p>
      </div>
    );
  return (
    <form
      className="guess"
      onSubmit={(e) => {
        e.preventDefault();
        if (!guess.trim()) return;
        setResult(scoreGuess(guess, text));
        onReveal();
      }}
    >
      <label className="caption__listen" htmlFor="guess">Ouça e escreva o que você entendeu:</label>
      <div className="guess__row">
        <input id="guess" className="guess__input" lang="en" autoComplete="off" autoCapitalize="off" spellCheck={false} value={guess} onChange={(e) => setGuess(e.target.value)} placeholder="Escreva em inglês..." />
        <button type="submit" className="cartoon-btn" disabled={!guess.trim()}>Conferir</button>
      </div>
    </form>
  );
}
