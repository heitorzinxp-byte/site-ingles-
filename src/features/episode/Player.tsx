"use client";
import Link from "next/link";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { loadSave, writeSave, type EpisodeSave } from "@/client/episodeSave";
import { canSpeak } from "@/client/speech";
import { playLine, preloadLines, stopVoice } from "@/client/voice";
import { SPEAKERS } from "@/content/speakers";
import { answer, current, next, skipScene, start, type Answer, type PlayerState } from "@/domain/episode/engine";
import type { Beat, Episode, Friend, Line, Speaker } from "@/domain/episode/types";
import { ChoicePanel, DecisionPanel, FreePanel, OrderPanel, PrepCard } from "./Ask";
import { PropCard } from "./props/PropCard";
import { WordCheck } from "./WordCheck";
import { WordsProvider, useWordBook } from "./words";
import { dueWord } from "@/domain/words";
import { EPISODES } from "@/content/episodes";

const VOCAB_PT = [...new Set(EPISODES.flatMap((e) => e.vocab.map((v) => v.pt)))];
import { EpisodeEnd } from "./EpisodeEnd";
import { GuessLine } from "./GuessLine";
import { playMusic, stopMusic } from "@/client/music";
import { LineText } from "./LineText";
import { Stage } from "./stage/Stage";

type Phase = "intro" | "play" | "end";

const PREFS = "varanda:prefs";
type Prefs = { autoplay: boolean; alwaysPt: boolean; earsOnly: boolean; music: boolean };

function loadPrefs(): Prefs {
  try {
    return { autoplay: true, alwaysPt: false, earsOnly: false, music: true, ...JSON.parse(localStorage.getItem(PREFS) ?? "{}") };
  } catch {
    return { autoplay: true, alwaysPt: false, earsOnly: false, music: true };
  }
}

export function Player({ episode }: { episode: Episode }) {
  const [phase, setPhase] = useState<Phase>("intro");
  const [state, setState] = useState<PlayerState>(() => start(episode));
  const [save, setSave] = useState<EpisodeSave | null>(null);
  const [cardScene, setCardScene] = useState<number | null>(0);
  const [prefs, setPrefs] = useState<Prefs>({ autoplay: true, alwaysPt: false, earsOnly: false, music: true });
  const [shown, setShown] = useState(false);
  /** The learner typed a guess for a listen-first line, so its words are already on screen. */
  const [guessed, setGuessed] = useState(false);
  /** Rewatching a finished episode: skipping is allowed and the first run's save is kept. */
  const [replay, setReplay] = useState(false);
  const [showPt, setShowPt] = useState(false);
  const [hinting, setHinting] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [poses, setPoses] = useState<Partial<Record<Speaker, string>>>({});
  const [voiceOk, setVoiceOk] = useState(true);
  const toastTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    setSave(loadSave(episode.number));
    setPrefs(loadPrefs());
    setVoiceOk(canSpeak());
  }, [episode.number]);

  function updatePrefs(p: Partial<Prefs>) {
    const nextPrefs = { ...prefs, ...p };
    setPrefs(nextPrefs);
    try {
      localStorage.setItem(PREFS, JSON.stringify(nextPrefs));
    } catch {
      /* fine without it */
    }
  }

  const beat = current(state);
  const scene = episode.scenes[state.scene];
  const showCard = phase === "play" && cardScene === state.scene;

  /** The line on stage right now: a spoken line, or the question someone is asking. */
  const line: Line | null = !showCard && beat ? (beat.kind === "line" ? beat : beat.kind === "free" && beat.ask ? beat.ask : null) : null;

  // an object shown during a scene stays up until the scene ends
  const [prop, setProp] = useState<string | null>(null);
  // words the learner marks as unknown, checked now and then before a task
  const wb = useWordBook(setProp);
  const [checked, setChecked] = useState<string | null>(null);
  useEffect(() => setProp(null), [state.scene]);

  useEffect(() => {
    if (!line) return;
    if (line.show) setProp(line.show);
    setShowPt(false);
    setShown(false);
    setGuessed(false);
    if (line.pose) setPoses((p) => ({ ...p, [line.who]: line.pose }));
    if (phase === "play" && prefs.autoplay) void playLine(episode.number, line.who, line.en);
  }, [line, phase, prefs.autoplay, episode.number]);

  useEffect(() => () => stopVoice(), []);

  // a light soundtrack that follows the place of the current scene
  useEffect(() => {
    if (phase === "play" && prefs.music) playMusic(scene.place);
    else stopMusic();
  }, [phase, prefs.music, scene.place]);
  useEffect(() => () => stopMusic(), []);

  // the current scene and the next one load into memory as soon as the episode page opens
  useEffect(() => {
    const scenes = episode.scenes.slice(state.scene, state.scene + 2);
    preloadLines(episode.number, scenes.flatMap((sc) => sceneLines(sc.beats)));
  }, [state.scene, episode]);

  const persist = useCallback(
    (s: PlayerState) => {
      if (!replay) writeSave(episode.number, { scene: s.scene, done: s.done, friendship: s.friendship, decisions: s.decisions });
    },
    [episode.number, replay],
  );

  function go(s: PlayerState) {
    if (s.scene !== state.scene && !s.done) {
      setCardScene(s.scene);
      setPoses({});
    }
    setState(s);
    persist(s);
    if (s.done) {
      stopVoice();
      setPhase("end");
    }
  }

  function begin(fromScene: number) {
    setReplay(save?.done === true);
    const s = start(episode, fromScene);
    const resumed = fromScene > 0 && save ? { ...s, friendship: save.friendship, decisions: save.decisions } : s;
    setState(resumed);
    setPoses({});
    setCardScene(resumed.scene);
    setPhase("play");
  }

  function commit(a: Answer) {
    const out = answer(episode, state, a);
    if ((out.result === "right" || out.result === "revealed") && beat && beat.kind !== "decision") wb.answer();
    if (out.result === "decided" && beat?.kind === "decision" && a.type === "decide") {
      const gained = Object.keys(beat.options[a.option].friendship ?? {}) as Friend[];
      if (gained.length) flash(`${gained.map((g) => SPEAKERS[g].name).join(" e ")} vai lembrar disso.`);
    }
    if (out.result !== "wrong") setHinting(false);
    go(out.state);
  }

  function flash(text: string) {
    setToast(text);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 3200);
  }

  const stageSpeaker: Speaker | null = hinting && scene.cast.includes("bento") ? "bento" : line ? line.who : null;
  const stagePoses = useMemo(
    () => (hinting && scene.cast.includes("bento") ? { ...poses, bento: "thinking" } : poses),
    [hinting, poses, scene.cast],
  );

  if (phase === "end") return <EpisodeEnd episode={episode} state={state} onReplay={() => begin(0)} words={Object.values(wb.book.words).filter((w) => w.ep === episode.number)} onUnmark={(en) => wb.toggle({ en, line: "", linePt: "", ep: episode.number })} />;

  if (phase === "intro") {
    const resumable = save && !save.done && save.scene > 0 ? save.scene : 0;
    return (
      <main className="ep ep--intro">
        <Link href="/" className="ep__back">Voltar para a Varanda</Link>
        <div className="intro">
          <div className="intro__stage">
            <Stage label="Rodoviária, com Bento e Kennedy" place={episode.scenes[0].place} cast={episode.scenes[0].cast} poses={{ kennedy: "confused", bento: "welcome" }} speaker={null} />
          </div>
          <div className="intro__text">
            <p className="intro__kicker">Episódio {episode.number}</p>
            <h1 className="intro__title">{episode.title}</h1>
            <p className="intro__summary">{episode.summary}</p>
            <dl className="intro__facts">
              <div><dt>Frase do episódio</dt><dd lang="en">{episode.mold.en} <span>{episode.mold.pt}</span></dd></div>
              <div><dt>Palavra de ligação</dt><dd lang="en">{episode.connective.en} <span>{episode.connective.pt}</span></dd></div>
              <div><dt>Duração</dt><dd>{episode.minutes}</dd></div>
            </dl>
            <div className="intro__actions">
              {resumable > 0 ? (
                <>
                  <button type="button" className="cartoon-btn cartoon-btn--primary" onClick={() => begin(resumable)}>
                    Continuar da cena {resumable + 1}
                  </button>
                  <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={() => begin(0)}>Começar do início</button>
                </>
              ) : (
                <button type="button" className="cartoon-btn cartoon-btn--primary" onClick={() => begin(0)}>
                  {save?.done ? "Assistir de novo" : "Assistir episódio"}
                </button>
              )}
            </div>
            {!voiceOk && <p className="intro__note">Este navegador não tem voz em inglês. As falas aparecem só em texto.</p>}
          </div>
        </div>
      </main>
    );
  }

  return (
    <WordsProvider value={wb}>
    <main className="ep">
      <header className="ep__bar">
        <Link href="/" className="ep__back">Sair</Link>
        <p className="ep__title">Episódio {episode.number}: {episode.title}</p>
        <ol className="ep__scenes" aria-label="Cenas">
          {episode.scenes.map((s, i) => (
            <li key={s.id} className={i < state.scene ? "is-past" : i === state.scene ? "is-now" : ""} aria-current={i === state.scene ? "step" : undefined}>
              <span className="sr-only">{s.title}</span>
            </li>
          ))}
        </ol>
        {replay && (
          <button type="button" className="icon-btn ep__skip" onClick={() => { stopVoice(); go(skipScene(episode, state)); }}>
            Pular cena
          </button>
        )}
        <div className="ep__prefs">
          <label><input type="checkbox" checked={prefs.autoplay} onChange={(e) => updatePrefs({ autoplay: e.target.checked })} /> Som automático</label>
          <label><input type="checkbox" checked={prefs.alwaysPt} onChange={(e) => updatePrefs({ alwaysPt: e.target.checked })} /> Tradução sempre</label>
          <label><input type="checkbox" checked={prefs.earsOnly} onChange={(e) => updatePrefs({ earsOnly: e.target.checked })} /> Só ouvir</label>
          <label><input type="checkbox" checked={prefs.music} onChange={(e) => updatePrefs({ music: e.target.checked })} /> Música</label>
        </div>
      </header>

      <div className="ep__stage">
        <Stage label={`${scene.title}. ${scene.context}`} place={scene.place} cast={scene.cast} poses={stagePoses} speaker={showCard ? null : stageSpeaker} />
        {toast && <p className="toast" role="status">{toast}</p>}
        {prop && !showCard && <PropCard key={prop} id={prop} />}
        {showCard && (
          <div className="scene-card">
            <p className="scene-card__n">Cena {state.scene + 1}</p>
            <p className="scene-card__title">{scene.title}</p>
          </div>
        )}
      </div>

      <div className="ep__deck">
        {showCard ? (
          <section className="caption caption--card">
            <p className="caption__context">{scene.context}</p>
            <button type="button" className="cartoon-btn cartoon-btn--primary" autoFocus onClick={() => setCardScene(null)}>Começar a cena</button>
          </section>
        ) : beat?.kind === "line" ? (
          <section className="caption" aria-live="polite">
            <div className="caption__who">
              <span className="nameplate" style={{ background: SPEAKERS[beat.who].color }}>{SPEAKERS[beat.who].name}</span>
              {beat.mood && <span className="caption__mood">{beat.mood}</span>}
            </div>
            {beat.listen ? (
              <p className="caption__listen">Escute a gravação. O texto aparece depois que você responder.</p>
            ) : (beat.hear || prefs.earsOnly) && !shown ? (
              <div className="caption__hear">
                <GuessLine key={beat.en} text={beat.en} onReveal={() => setGuessed(true)} />
                {!guessed && <button type="button" className="link-btn" onClick={() => setShown(true)}>Só mostrar o texto</button>}
              </div>
            ) : (
              <p className="caption__en" lang="en"><LineText text={beat.en} vocab={episode.vocab} pt={beat.pt} ep={episode.number} /></p>
            )}
            {!beat.listen && (!(beat.hear || prefs.earsOnly) || shown || guessed) && (showPt || prefs.alwaysPt) && <p className="caption__pt">{beat.pt}</p>}
            <div className="caption__controls">
              <button type="button" className="icon-btn" onClick={() => playLine(episode.number, beat.who, beat.en)}>Ouvir de novo</button>
              <button type="button" className="icon-btn" onClick={() => playLine(episode.number, beat.who, beat.en, { slow: true })}>Mais devagar</button>
              {!beat.listen && !prefs.alwaysPt && (!(beat.hear || prefs.earsOnly) || shown || guessed) && (
                <button type="button" className="icon-btn" aria-pressed={showPt} onClick={() => setShowPt((v) => !v)}>
                  {showPt ? "Esconder tradução" : "Ver tradução"}
                </button>
              )}
              <button type="button" className="cartoon-btn cartoon-btn--primary caption__next" autoFocus onClick={() => go(next(episode, state))}>
                Continuar
              </button>
            </div>
          </section>
        ) : beat?.kind === "note" ? (
          <section className="caption caption--note" aria-live="polite">
            <p className="caption__context">{beat.text}</p>
            <div className="caption__controls">
              <button type="button" className="cartoon-btn cartoon-btn--primary caption__next" autoFocus onClick={() => go(next(episode, state))}>Continuar</button>
            </div>
          </section>
        ) : beat?.kind === "prep" ? (
          <PrepCard ep={episode.number} beat={beat} onNext={() => go(next(episode, state))} />
        ) : (beat?.kind === "choice" || beat?.kind === "order" || beat?.kind === "free") && checked !== beat.id && dueWord(wb.book) ? (
          <WordCheck key={dueWord(wb.book)!.key} word={dueWord(wb.book)!} pool={VOCAB_PT} onDone={() => setChecked(beat.id)} />
        ) : beat?.kind === "order" ? (
          <OrderPanel key={beat.id} beat={beat} attempts={state.attempts[beat.id] ?? 0} onCommit={commit} onHint={setHinting} />
        ) : beat?.kind === "choice" ? (
          <ChoicePanel key={beat.id} ep={episode.number} beat={beat} attempts={state.attempts[beat.id] ?? 0} onCommit={commit} onHint={setHinting} />
        ) : beat?.kind === "free" ? (
          <FreePanel key={beat.id} ep={episode.number} beat={beat} vocab={episode.vocab} onCommit={commit} onHint={setHinting} />
        ) : null}
        {replay && (beat?.kind === "choice" || beat?.kind === "free" || beat?.kind === "order") && (
          <button type="button" className="link-btn ep__skip-q" onClick={() => commit({ type: "reveal" })}>Pular pergunta</button>
        )}
        {beat?.kind === "decision" ? (
          <DecisionPanel key={beat.id} beat={beat} onCommit={commit} />
        ) : null}
      </div>
    </main>
    </WordsProvider>
  );
}

/** Every spoken line a scene can reach, to preload its audio. */
function sceneLines(beats: Beat[], out: Line[] = []): Line[] {
  for (const b of beats) {
    if (b.kind === "line") out.push(b);
    if (b.kind === "prep" && b.example) out.push({ kind: "line", who: "bento", en: b.example.en, pt: b.example.pt });
    if (b.kind === "order") sceneLines(b.right, out);
    if (b.kind === "choice") { if (b.replay) out.push(b.replay); sceneLines(b.right, out); }
    if (b.kind === "free") { if (b.ask) out.push(b.ask); out.push(...(b.recall ?? [])); sceneLines(b.right, out); for (const r of b.routes ?? []) sceneLines(r.then, out); }
    if (b.kind === "decision") for (const o of b.options) sceneLines(o.then, out);
  }
  return out;
}
