"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { playLine } from "@/client/voice";
import { PROPS } from "@/features/episode/props/props.generated";
import "@/features/episode/props/props.css";
import { findMolds } from "./molds";
import "./refrao.css";

/**
 * "Refrão novo" with Lola: the learner picks a song they love. Its lyrics are pasted by the learner and stay
 * in this browser only (the site never stores or publishes lyrics). Lola points out the episode molds inside
 * the chorus, then the learner writes a new chorus of their own with one of them.
 */
const KEY = "varanda:refrao";
type Saved = { artist: string; song: string; link: string; chorus: string; mine: { text: string; at: number; song?: string }[] };
const EMPTY: Saved = { artist: "", song: "", link: "", chorus: "", mine: [] };

/** The learner's own list (titles only). */
const PICKS: Record<string, string[]> = {
  "Daniel Caesar": ["Best Part", "Peaches", "Get You"],
  Drake: ["One Dance", "God's Plan", "Passionfruit"],
  "Frank Ocean": ["Pink + White", "Thinkin Bout You", "Lost"],
  Giveon: ["Peaches", "Heartbreak Anniversary", "Chicago Freestyle"],
  "Justin Bieber": ["STAY", "Love Yourself", "Let Me Love You"],
  "Kanye West": ["Heartless", "Flashing Lights", "Ni**as in Paris"],
  "Post Malone": ["Sunflower", "rockstar", "Circles"],
  SZA: ["All The Stars", "Kill Bill", "Kiss Me More"],
  "The Kid LAROI": ["STAY", "NIGHTS LIKE THIS", "WITHOUT YOU"],
  "The Weeknd": ["Blinding Lights", "Starboy", "Die For You"],
  "Tyler, The Creator": ["See You Again", "EARFQUAKE", "After The Storm"],
};
const hue = (s: string) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
const initials = (s: string) => s.replace(/^The /, "").split(/[\s,]+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("");

export function Refrao() {
  const [s, setS] = useState<Saved>(EMPTY);
  const [artist, setArtist] = useState(Object.keys(PICKS)[0]);
  const [draft, setDraft] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  useEffect(() => {
    try {
      const saved = { ...EMPTY, ...JSON.parse(localStorage.getItem(KEY) ?? "{}") } as Saved;
      setS(saved);
      if (PICKS[saved.artist]) setArtist(saved.artist);
    } catch {
      /* starts empty */
    }
  }, []);
  const save = (n: Saved) => {
    setS(n);
    try {
      localStorage.setItem(KEY, JSON.stringify(n));
    } catch {
      /* fine without it */
    }
  };
  const playing = Boolean(s.artist && s.song);
  const found = findMolds(s.chorus);
  const mineFound = findMolds(draft);
  const lines = draft.split("\n").filter((l) => l.trim()).length;
  const search = `https://www.youtube.com/results?search_query=${encodeURIComponent(`${s.artist} ${s.song} official`)}`;

  function keep() {
    if (lines < 2) return setMsg({ ok: false, text: "Escreve pelo menos duas linhas, parceiro. Refrão é curtinho, mas tem volta!" });
    if (!mineFound.length) return setMsg({ ok: false, text: "Falta um molde. Tenta encaixar um I want to, I need to, Can I ou because." });
    save({ ...s, mine: [{ text: draft.trim(), at: Date.now(), song: playing ? `${s.artist} · ${s.song}` : undefined }, ...s.mine] });
    setDraft("");
    setMsg({ ok: true, text: `Ficou com cara de música! Você usou ${mineFound.map((m) => m.en).join(", ")}.` });
  }

  return (
    <main className="rf" data-playing={playing ? "" : undefined}>
      <div className="rf__glow" aria-hidden="true" />
      <nav className="rf__top">
        <Link href="/">← Estação Varanda</Link>
        <span>Atividade livre</span>
      </nav>

      <header className="rf__hero">
        <div className="rf__intro">
          <p className="rf__kicker">com Lola Reyes · direto de San Antonio</p>
          <h1>Refrão<br />novo</h1>
          <p className="rf__lede">Escolha uma música que você ama. A gente acha nela os moldes dos episódios, e depois você escreve um refrão seu.</p>
        </div>
        <div className="rf__stage">
          {/* eslint-disable-next-line @next/next/no-img-element -- cut-out */}
          <img src="/characters/lola/cheering.webp" alt="Lola Reyes" className="rf__lola" />
          <div className="rf__deck prop-art" aria-hidden="true" dangerouslySetInnerHTML={{ __html: PROPS.turntable.svg }} />
          <div className="rf__eq" aria-hidden="true">{Array.from({ length: 9 }, (_, i) => <span key={i} style={{ animationDelay: `${-i * 0.13}s` }} />)}</div>
        </div>
      </header>

      <section className="rf__now" aria-live="polite">
        <span className="rf__disc" aria-hidden="true" style={{ ["--h" as string]: hue(s.artist || "lola") }} />
        <div>
          <p className="rf__label">{playing ? "Tocando agora" : "Nada tocando"}</p>
          <p className="rf__track">{playing ? <><b>{s.song}</b> · {s.artist}</> : "Escolha uma música abaixo"}</p>
        </div>
        {playing && <a className="rf__btn" href={s.link || search} target="_blank" rel="noreferrer">{s.link ? "Ouvir" : "Achar o vídeo oficial"}</a>}
      </section>

      <section className="rf__block" aria-labelledby="rf1">
        <h2 id="rf1"><span>01</span> A música</h2>
        <div className="rf__artists" role="tablist" aria-label="Artistas">
          {Object.keys(PICKS).map((a) => (
            <button key={a} type="button" role="tab" aria-selected={artist === a} onClick={() => setArtist(a)}>{a}</button>
          ))}
        </div>
        <div className="rf__crate">
          {PICKS[artist].map((t) => {
            const on = s.artist === artist && s.song === t;
            return (
              <button key={t} type="button" className="rf__cover" aria-pressed={on} style={{ ["--h" as string]: hue(artist + t) }} onClick={() => save({ ...s, artist, song: t, link: on ? s.link : "" })}>
                <span className="rf__art" aria-hidden="true">{initials(artist)}</span>
                <span className="rf__title">{t}</span>
                <span className="rf__by">{artist}</span>
              </button>
            );
          })}
        </div>
        <details className="rf__other">
          <summary>Outra música ou link do vídeo</summary>
          <div className="rf__fields">
            <label>Artista<input value={s.artist} onChange={(e) => save({ ...s, artist: e.target.value })} /></label>
            <label>Música<input value={s.song} onChange={(e) => save({ ...s, song: e.target.value })} /></label>
            <label>Link do vídeo oficial<input type="url" value={s.link} onChange={(e) => save({ ...s, link: e.target.value })} placeholder="https://www.youtube.com/..." /></label>
          </div>
        </details>
      </section>

      <div className="rf__pair">
        <section className="rf__block" aria-labelledby="rf2">
          <h2 id="rf2"><span>02</span> Cole o refrão</h2>
          <p className="rf__hint">Só o refrão, umas quatro linhas, de um site de letras ou do vídeo oficial. Ele fica só neste navegador.</p>
          <textarea className="rf__paper" lang="en" rows={6} value={s.chorus} onChange={(e) => save({ ...s, chorus: e.target.value })} aria-label="Refrão em inglês" />
          {s.chorus.trim() && (
            <div className="rf__found" aria-live="polite">
              <p className="rf__label">{found.length ? `Lola achou ${found.length} molde${found.length > 1 ? "s" : ""}` : "Nenhum molde dos episódios aqui"}</p>
              {found.length ? (
                <ul>
                  {found.map((m) => (
                    <li key={m.en}>
                      <button type="button" className="rf__mold" onClick={() => void playLine(0, "bento", m.en.split(" /")[0])} aria-label={`Ouvir ${m.en}`}>{m.en}</button>
                      <span className="rf__pt">{m.pt}</span>
                      <span className="rf__in" lang="en">“{m.line}”</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="rf__hint">Tudo bem! Repare nas palavras que se repetem: o refrão sempre volta nelas.</p>
              )}
            </div>
          )}
        </section>

        <section className="rf__block" aria-labelledby="rf3">
          <h2 id="rf3"><span>03</span> Seu refrão novo</h2>
          <p className="rf__hint">De 2 a 4 linhas suas, no clima da música, com pelo menos um molde.</p>
          <p className="rf__molds" lang="en"><span>I want to ___</span><span>I need to ___</span><span>Can I ___?</span><span>___ because ___</span></p>
          <textarea className="rf__paper rf__paper--lined" lang="en" rows={4} value={draft} onChange={(e) => { setDraft(e.target.value); setMsg(null); }} placeholder={"I want to dance tonight\nbecause the night is young"} aria-label="Seu refrão" />
          <button type="button" className="rf__btn rf__btn--big" onClick={keep}>Mostrar para a Lola</button>
          {msg && (
            <p className="rf__says" data-ok={msg.ok ? "" : undefined} role="status">
              {/* eslint-disable-next-line @next/next/no-img-element -- face */}
              <img src="/characters/lola/close.webp" alt="" />
              <span><b>Lola:</b> {msg.text}</span>
            </p>
          )}
        </section>
      </div>

      {s.mine.length > 0 && (
        <section className="rf__block" aria-labelledby="rf4">
          <h2 id="rf4"><span>04</span> Seus refrões</h2>
          <ol className="rf__tracks">
            {s.mine.map((m, i) => (
              <li key={m.at}>
                <span className="rf__n">{String(s.mine.length - i).padStart(2, "0")}</span>
                <span className="rf__lyric" lang="en">{m.text}</span>
                {m.song && <span className="rf__by">inspirado em {m.song}</span>}
              </li>
            ))}
          </ol>
        </section>
      )}
    </main>
  );
}
