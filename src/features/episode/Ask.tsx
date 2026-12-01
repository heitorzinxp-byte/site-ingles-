"use client";
import { useState } from "react";
import { playLine } from "@/client/voice";
import { SPEAKERS } from "@/content/speakers";
import { checkFree, foundTerms, type FreeResult } from "@/domain/episode/checkAnswer";
import type { Answer } from "@/domain/episode/engine";
import type { Choice, Decision, Free, Speaker, VocabItem } from "@/domain/episode/types";
import { LineText } from "./LineText";

type Commit = (a: Answer) => void;

/** A small round face of a speaker, cropped from their cut-out. */
function Face({ who, pose }: { who: Speaker; pose?: string }) {
  const info = SPEAKERS[who];
  if (!info.art) return null;
  // eslint-disable-next-line @next/next/no-img-element -- static cut-out
  return <img className="face" src={`/characters/${info.art}/${pose ?? info.defaultPose}.webp`} alt="" aria-hidden="true" />;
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
      {beat.recall && (
        <div className="ask__recall">
          <p className="ask__recall-title">Relembre o que cada um disse</p>
          <ul>
            {beat.recall.map((l) => (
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
      )}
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
            <p lang="en"><LineText text={beat.ask.en} vocab={vocab} /></p>
          )}
          <button type="button" className="icon-btn" aria-label="Ouvir a pergunta" onClick={() => playLine(ep, who, beat.ask!.en)}>Ouvir</button>
          {beat.ask.listen && <button type="button" className="icon-btn" onClick={() => playLine(ep, who, beat.ask!.en, { slow: true })}>Mais devagar</button>}
        </div>
      )}
      <h2 id="ask-title" className="ask__prompt">{beat.prompt}</h2>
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
        <button type="button" className="link-btn" onClick={startHelp}>Me dá uma ajuda</button>
      )}
      {beat.help && helping && !accepted && (
        <div className="ask__help">
          <p className="ask__frame" lang="en">{beat.help.frame}</p>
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
          <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => { onHint(false); onCommit({ type: "reveal" }); }}>Seguir assim mesmo</button>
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
