"use client";
import { useState } from "react";
import { playLine } from "@/client/voice";
import { PROPS } from "./props.generated";
import "./props.css";

/** The object the conversation is about, drawn over the stage. Tap a word to light its part and hear it. */
export function PropCard({ id }: { id: string }) {
  const fig = PROPS[id];
  const [on, setOn] = useState<string | null>(null);
  const [small, setSmall] = useState(false);
  if (!fig) return null;
  const part = fig.parts.find((p) => p.id === on) ?? null;
  // the generated art marks parts with data-part; the chosen one gets data-on
  const svg = on ? fig.svg.replaceAll(`data-part="${on}"`, `data-part="${on}" data-on=""`) : fig.svg;

  if (small)
    return (
      <button type="button" className="prop-card prop-card--small cartoon-btn" onClick={() => setSmall(false)}>
        Ver: {fig.title}
      </button>
    );

  return (
    <aside className="prop-card" aria-label={`Objeto: ${fig.title}`}>
      <div className="prop-card__head">
        <span className="prop-card__fig">Objeto</span>
        <p className="prop-card__title" lang="en">{fig.title}</p>
        <button type="button" className="prop-card__close" aria-label="Minimizar" onClick={() => setSmall(true)}>–</button>
      </div>
      <p className="prop-card__pt">{fig.pt}</p>
      <div className="prop-art" data-focus={on ? "" : undefined} role="img" aria-label={fig.title} dangerouslySetInnerHTML={{ __html: svg }} />
      <div className="prop-card__parts" role="group" aria-label="Partes em inglês">
        {fig.parts.map((p) => (
          <button
            key={p.id}
            type="button"
            className="chip-word"
            lang="en"
            aria-pressed={on === p.id}
            onClick={() => {
              setOn(on === p.id ? null : p.id);
              if (on !== p.id) void playLine(0, "bento", p.en);
            }}
          >
            {p.en}
          </button>
        ))}
      </div>
      <p className="prop-card__readout" aria-live="polite">{part ? <><span lang="en">{part.en}</span> = {part.pt}</> : "Toque numa palavra para ver a peça."}</p>
    </aside>
  );
}
