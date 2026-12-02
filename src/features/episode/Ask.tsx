"use client";
import { useState } from "react";
import { playLine } from "@/client/voice";
import { SPEAKERS } from "@/content/speakers";
import { checkFree, foundTerms, type FreeResult } from "@/domain/episode/checkAnswer";
import type { Answer } from "@/domain/episode/engine";
import type { Choice, Decision, Free, Line, Order, Prep, Speaker, VocabItem } from "@/domain/episode/types";
import { LineText } from "./LineText";

type Commit = (a: Answer) => void;

/** A small round face of a speaker, cropped from their cut-out. */
function Face({ who, pose }: { who: Speaker; pose?: string }) {
  const info = SPEAKERS[who];
  if (!info.art) return null;
  // eslint-disable-next-line @next/next/no-img-element -- static cut-out
  return <img className="face" src={`/characters/${info.art}/${pose ?? info.defaultPose}.webp`} alt="" aria-hidden="true" />;
}

/** Lines said earlier that the answer depends on, to read and hear again. */
function Recall({ ep, lines }: { ep: number; lines: Line[] }) {
  return (
    <div className="ask__recall">
      <p className="ask__recall-title">Relembre o que foi dito</p>
      <ul>
        {lines.map((l) => (
          <li key={l.who + l.en}>
            <Face who={l.who} pose={l.pose} />
            <span className="ask__recall-text">
              <strong>{SPEAKERS[l.who].name}</strong>
              <span lang="en">{l.en}</span>
            </span>
            <button type="button" className="icon-btn" aria-label={`Ouvir ${SPEAKERS[l.who].name} de novo`} onClick={() => playLine(ep, l.who, l.en)}>Ouvir</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** The warning before a task: what to do, the mold, and one example with its translation. */
export function PrepCard({ ep, beat, onNext }: { ep: number; beat: Prep; onNext: () => void }) {
  return (
    <section className="caption prep" aria-labelledby="prep-title">
      <p className="ask__label">Antes de responder</p>
      <h2 id="prep-title" className="prep__task">{beat.task}</h2>
      {beat.mold && <p className="prep__mold" lang="en">{beat.mold}</p>}
      {beat.example && (
        <div className="prep__example">
          <button type="button" className="icon-btn" aria-label="Ouvir o exemplo" onClick={() => playLine(ep, "bento", beat.example!.en)}>Ouvir</button>
          <p>
            <span lang="en">{beat.example.en}</span>
            <span className="prep__pt">{beat.example.pt}</span>
          </p>
        </div>
      )}
      {beat.tip && <p className="prep__tip">{beat.tip}</p>}
      <div className="caption__controls">
        <button type="button" className="cartoon-btn cartoon-btn--primary caption__next" autoFocus onClick={onNext}>Entendi, vamos lá</button>
      </div>
    </section>
  );
}

/** A fixed shuffle (the same every time), so the pieces never start in the right order. */
function shuffled(words: string[]): string[] {
  const out = words.map((w, i) => ({ w, k: (i * 7919 + w.length * 104729) % 97 }));
  out.sort((a, b) => a.k - b.k);
  const list = out.map((o) => o.w);
  return list.join(" ") === words.join(" ") ? [...list.slice(1), list[0]] : list;
}

/** Tap the pieces in order to build the sentence. */
export function OrderPanel({ beat, attempts, onCommit, onHint }: { beat: Order; attempts: number; onCommit: Commit; onHint: (on: boolean) => void }) {
  const [pool] = useState(() => shuffled([...beat.words, ...(beat.extra ?? [])]).map((w, i) => ({ w, i })));
  const [picked, setPicked] = useState<number[]>([]);
  const [state, setState] = useState<"building" | "wrong" | "right">("building");
  const built = picked.map((i) => pool[i].w);

  function check() {
    const ok = built.join(" ").toLowerCase() === beat.words.join(" ").toLowerCase();
    setState(ok ? "right" : "wrong");
    onHint(!ok);
    if (!ok) onCommit({ type: "arrange", words: built });
  }

  return (
    <section className="ask" aria-labelledby="ask-title">
      <p className="ask__label">{beat.label}</p>
      <h2 id="ask-title" className="ask__prompt">{beat.prompt}</h2>
      <p className="order__pt">&ldquo;{beat.pt}&rdquo;</p>
      <div className="order__line" lang="en" aria-label="Sua frase">
        {built.length ? (
          picked.map((i) => (
            <button key={i} type="button" className="chip-word chip-word--placed" disabled={state === "right"} onClick={() => { setPicked((p) => p.filter((x) => x !== i)); setState("building"); }}>
              {pool[i].w}
            </button>
          ))
        ) : (
          <span className="order__empty">Toque nas peças abaixo, na ordem.</span>
        )}
      </div>
      <div className="ask__chips" role="group" aria-label="Peças em inglês">
        {pool.map((p) => (
          <button key={p.i} type="button" className="chip-word" lang="en" disabled={picked.includes(p.i) || state === "right"} onClick={() => { setPicked((x) => [...x, p.i]); setState("building"); }}>
            {p.w}
          </button>
        ))}
      </div>
      {state !== "right" && (
        <button type="button" className="cartoon-btn cartoon-btn--primary" disabled={!picked.length} onClick={check}>Conferir</button>
      )}
      {state === "wrong" && <BentoHint text={beat.hint} />}
      {state === "right" && (
        <div className="ask__done" role="status">
          <p className="ask__yay">Isso! A frase ficou certinha.</p>
          <button type="button" className="cartoon-btn cartoon-btn--primary" autoFocus onClick={() => onCommit({ type: "arrange", words: built })}>Continuar</button>
        </div>
      )}
      {state === "wrong" && attempts >= 2 && (
        <div className="ask__done">
          <p className="ask__transcript">A frase é: <span lang="en">&ldquo;{beat.words.join(" ")}&rdquo;</span></p>
          <button type="button" className="link-btn" onClick={() => { onHint(false); onCommit({ type: "reveal" }); }}>Entendi, seguir</button>
        </div>
      )}
    </section>
  );
}

function BentoHint({ text }: { text: string }) {
  return (
    <p className="ask__hint" role="status">
      <strong>Bento:</strong> {text}
    </p>
  );
}

export function ChoicePanel({ ep, beat, attempts, onCommit, onHint }: { ep: number; beat: Choice; attempts: number; onCommit: Commit; onHint: (on: boolean) => void }) {
  const [solved, setSolved] = useState<number | null>(null);
  const [tried, setTried] = useState<number[]>([]);
  const wrong = tried.length > 0 && solved === null;

  function pick(i: number) {
    if (i === beat.answer) {
      setSolved(i);
      onHint(false);
    } else {
      setTried((t) => [...t, i]);
      onHint(true);
      onCommit({ type: "choose", option: i });
    }
  }

  return (
    <section className="ask" aria-labelledby="ask-title">
      <p className="ask__label">{beat.label}</p>
      <h2 id="ask-title" className="ask__prompt">{beat.prompt}</h2>
      {beat.sentence && <p className="ask__sentence" lang="en">{beat.sentence.replace("___", solved !== null ? beat.options[solved] : "___")}</p>}
      {beat.replay && (
        <div className="ask__replay">
          <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => playLine(ep, beat.replay!.who, beat.replay!.en)}>Ouvir a gravação</button>
          <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => playLine(ep, beat.replay!.who, beat.replay!.en, { slow: true })}>Mais devagar</button>
        </div>
      )}
      {beat.recall && <Recall ep={ep} lines={beat.recall} />}
      <div className="ask__options" role="group" aria-label="Opções">
        {beat.options.map((o, i) => (
          <button
            key={o}
            type="button"
            lang={o.startsWith("(") ? "pt-BR" : "en"}
            className={`option ${beat.optionWho ? "option--who" : ""} ${solved === i ? "option--right" : ""} ${tried.includes(i) ? "option--tried" : ""}`}
            disabled={solved !== null || tried.includes(i)}
            onClick={() => pick(i)}
          >
            {beat.optionWho && <Face who={beat.optionWho[i]} />}
            {o}
          </button>
        ))}
      </div>
      {wrong && <BentoHint text={beat.hint} />}
      {solved !== null && (
        <div className="ask__done" role="status">
          <p className="ask__yay">Isso!</p>
          {beat.replay && (
            <p className="ask__transcript">
              A gravação dizia: <span lang="en">&ldquo;{beat.replay.en}&rdquo;</span> <span className="ask__pt">{beat.replay.pt}</span>
            </p>
          )}
          <button type="button" className="cartoon-btn cartoon-btn--primary" autoFocus onClick={() => onCommit({ type: "choose", option: solved })}>Continuar</button>
        </div>
      )}
      {wrong && attempts >= 2 && (
        <button type="button" className="link-btn" onClick={() => { onHint(false); onCommit({ type: "reveal" }); }}>
          Mostrar a resposta e seguir
        </button>
      )}
    </section>
  );
}

const REASON: Partial<Record<Exclude<FreeResult, { ok: true }>["reason"], string>> = {
  empty: "Escreve alguma coisa, nem que seja curtinha.",
  portuguese: "Agora tenta em inglês, parceiro. Pode ser bem simples!",
  short: "Fala um pouquinho mais: umas três palavras já resolvem.",
};

export function FreePanel({ ep, beat, vocab, onCommit, onHint }: { ep: number; beat: Free; vocab: VocabItem[]; onCommit: Commit; onHint: (on: boolean) => void }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState<FreeResult | null>(null);
  const [showModel, setShowModel] = useState(false);
  const [helping, setHelping] = useState(false);
  const accepted = result?.ok === true;
  const found = accepted ? foundTerms(text, beat.accept) : [];

  function startHelp() {
    setHelping(true);
    if (beat.help && !text.trim()) setText(beat.help.start);
  }

  function addWord(word: string) {
    setText((t) => (t && !t.endsWith(" ") ? `${t} ${word}` : `${t}${word}`));
  }

  function send(e: React.FormEvent) {
    e.preventDefault();
    const r = checkFree(text, beat.accept);
    setResult(r);
    onHint(!r.ok);
    if (!r.ok) onCommit({ type: "submit", text });
  }

  const who = beat.ask?.who;
  return (
    <section className="ask" aria-labelledby="ask-title">
      <p className="ask__label">{beat.label}</p>
      {beat.ask && who && (
        <div className="ask__quote">
          <span className="nameplate" style={{ background: SPEAKERS[who].color }}>{SPEAKERS[who].name}</span>
          {beat.ask.listen ? (
            <p className="ask__secret">Gravação: ouça quantas vezes quiser</p>
          ) : (
            <p lang="en"><LineText text={beat.ask.en} vocab={vocab} pt={beat.ask.pt} ep={ep} /></p>
          )}
          {!beat.ask.listen && <p className="ask__qpt">{beat.ask.pt}</p>}
          <button type="button" className="icon-btn" aria-label="Ouvir a pergunta" onClick={() => playLine(ep, who, beat.ask!.en)}>Ouvir</button>
          {beat.ask.listen && <button type="button" className="icon-btn" onClick={() => playLine(ep, who, beat.ask!.en, { slow: true })}>Mais devagar</button>}
        </div>
      )}
      <h2 id="ask-title" className="ask__prompt">{beat.prompt}</h2>
      {beat.recall && <Recall ep={ep} lines={beat.recall} />}
      {beat.help && !accepted && (
        <p className="ask__shape">
          Responda assim: <span lang="en">{beat.help.frame}</span>
        </p>
      )}
      <form onSubmit={send} className="ask__form">
        <label className="sr-only" htmlFor={`free-${beat.id}`}>Sua resposta em inglês</label>
        <textarea
          id={`free-${beat.id}`}
          lang="en"
          rows={2}
          value={text}
          readOnly={accepted}
          placeholder="Escreva em inglês..."
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              e.currentTarget.form?.requestSubmit();
            }
          }}
          autoFocus
        />
        {!accepted && <button type="submit" className="cartoon-btn cartoon-btn--primary">Enviar</button>}
      </form>
      {beat.help && !accepted && !helping && (
        <button type="button" className="link-btn" onClick={startHelp}>Me dá as peças</button>
      )}
      {beat.help && helping && !accepted && (
        <div className="ask__help">
          <div className="ask__chips" role="group" aria-label="Peças em inglês para encaixar">
            {beat.help.words.map((w) => (
              <button key={w} type="button" className="chip-word" lang="en" onClick={() => addWord(w)}>{w}</button>
            ))}
          </div>
        </div>
      )}
      {result && !result.ok && <BentoHint text={REASON[result.reason] ?? beat.hint} />}
      {accepted && (
        <div className="ask__done" role="status">
          <p className="ask__yay">Boa! Deu pra entender.</p>
          {(found.length > 0 || beat.accept.pattern) && (
            <p className="ask__found">
              {beat.accept.pattern ? "Você usou a estrutura certa" : "Reconheci"}
              {found.length > 0 && <>: <span lang="en">{found.join(", ")}</span></>}.
            </p>
          )}
          <p className="ask__transcript">Outra forma de dizer: <span lang="en">&ldquo;{beat.model}&rdquo;</span></p>
          <button type="button" className="cartoon-btn cartoon-btn--primary" autoFocus onClick={() => onCommit({ type: "submit", text })}>Continuar</button>
        </div>
      )}
      {result && !result.ok && !showModel && (
        <button type="button" className="link-btn" onClick={() => setShowModel(true)}>Ver uma resposta de exemplo</button>
      )}
      {showModel && !accepted && (
        <div className="ask__done">
          <p className="ask__transcript">
            Por exemplo: <span lang="en">&ldquo;{beat.model}&rdquo;</span>
          </p>
          <p className="ask__alts" lang="en">{beat.alternatives.join("  /  ")}</p>
          <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => { setText(beat.model); setResult(null); setShowModel(false); }}>Copiar esta resposta</button>
          <button type="button" className="link-btn" onClick={() => { onHint(false); onCommit({ type: "reveal" }); }}>Seguir sem responder</button>
        </div>
      )}
    </section>
  );
}

export function DecisionPanel({ beat, onCommit }: { beat: Decision; onCommit: Commit }) {
  return (
    <section className="ask ask--decision" aria-labelledby="ask-title">
      <p className="ask__label">Sua decisão: {beat.label.toLowerCase()}</p>
      <h2 id="ask-title" className="ask__prompt">{beat.prompt}</h2>
      <div className="ask__options ask__options--wide">
        {beat.options.map((o, i) => (
          <button key={o.text} type="button" className="option option--decision" onClick={() => onCommit({ type: "decide", option: i })}>
            {o.text}
          </button>
        ))}
      </div>
    </section>
  );
}
