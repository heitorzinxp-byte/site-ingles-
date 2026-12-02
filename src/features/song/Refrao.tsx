"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { findMolds } from "./molds";
import "./refrao.css";

/**
 * "Refrão novo" with Lola: the learner brings a song they like. Its lyrics are pasted by the learner and stay
 * in this browser only (the site never stores or publishes lyrics). Lola points out the molds from the
 * episodes inside the chorus, then the learner writes a new chorus of their own with one of them.
 */
const KEY = "varanda:refrao";
type Saved = { artist: string; song: string; link: string; chorus: string; mine: { text: string; at: number }[] };
/** Songs the learner picked (titles only; no lyrics are kept in the site). */
const PICKS: Record<string, string[]> = {"Daniel Caesar": ["Best Part", "Peaches", "Get You"], "Drake": ["One Dance", "God's Plan", "Passionfruit"], "Frank Ocean": ["Pink + White", "Thinkin Bout You", "Lost"], "Giveon": ["Peaches", "Heartbreak Anniversary", "Chicago Freestyle"], "Justin Bieber": ["STAY", "Love Yourself", "Let Me Love You"], "Kanye West": ["Heartless", "Flashing Lights", "Ni**as in Paris"], "Post Malone": ["Sunflower", "rockstar", "Circles"], "SZA": ["All The Stars", "Kill Bill", "Kiss Me More"], "The Kid LAROI": ["STAY", "NIGHTS LIKE THIS", "WITHOUT YOU"], "The Weeknd": ["Blinding Lights", "Starboy", "Die For You"], "Tyler, The Creator": ["See You Again", "EARFQUAKE", "After The Storm"]};
const EMPTY: Saved = { artist: "", song: "", link: "", chorus: "", mine: [] };

export function Refrao() {
  const [s, setS] = useState<Saved>(EMPTY);
  const [draft, setDraft] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  useEffect(() => {
    try {
      setS({ ...EMPTY, ...JSON.parse(localStorage.getItem(KEY) ?? "{}") });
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
  const found = findMolds(s.chorus);
  const mineFound = findMolds(draft);
  const lines = draft.split("\n").filter((l) => l.trim()).length;
  const search = `https://www.youtube.com/results?search_query=${encodeURIComponent(`${s.artist} ${s.song} official`)}`;

  function keep() {
    if (lines < 2) return setMsg("Lola: escreve pelo menos duas linhas, parceiro. Refrão é curtinho, mas tem volta!");
    if (!mineFound.length) return setMsg("Lola: falta um molde. Tenta encaixar um I want to, I need to, Can I ou because.");
    save({ ...s, mine: [{ text: draft.trim(), at: Date.now() }, ...s.mine] });
    setDraft("");
    setMsg(`Lola: ficou com cara de música! Você usou ${mineFound.map((m) => m.en).join(", ")}.`);
  }

  return (
    <main className="song">
      <header className="song__head">
        <Link href="/" className="song__back">← Varanda</Link>
        {/* eslint-disable-next-line @next/next/no-img-element -- cut-out */}
        <img src="/characters/lola/front.webp" alt="" className="song__lola" />
        <div>
          <p className="song__kicker">Refrão novo, com Lola Reyes</p>
          <h1>Traz a música, que a gente acha os moldes nela</h1>
          <p className="song__note">Escolha uma música de um artista que você curte. A letra você cola aqui e ela fica só no seu navegador: o site não guarda nem publica letras.</p>
        </div>
      </header>

      <section className="song__card" aria-labelledby="s1">
        <h2 id="s1">1. A música</h2>
        <label>Escolha da sua lista
          <select value={`${s.artist}|${s.song}`} onChange={(e) => { const [artist, song] = e.target.value.split("|"); save({ ...s, artist, song, link: "" }); }}>
            <option value="|">Outra música</option>
            {Object.entries(PICKS).map(([a, songs]) => (
              <optgroup key={a} label={a}>{songs.map((t) => <option key={t} value={`${a}|${t}`}>{t}</option>)}</optgroup>
            ))}
          </select>
        </label>
        <div className="song__row">
          <label>Artista<input value={s.artist} onChange={(e) => save({ ...s, artist: e.target.value })} /></label>
          <label>Música<input value={s.song} onChange={(e) => save({ ...s, song: e.target.value })} /></label>
        </div>
        <label>Link do vídeo oficial (opcional)<input type="url" value={s.link} onChange={(e) => save({ ...s, link: e.target.value })} placeholder="https://www.youtube.com/..." /></label>
        {(s.link || (s.artist && s.song)) && (
          <a className="cartoon-btn cartoon-btn--secondary" href={s.link || search} target="_blank" rel="noreferrer">
            {s.link ? "Ouvir a música" : "Procurar o vídeo oficial"}
          </a>
        )}
      </section>

      <section className="song__card" aria-labelledby="s2">
        <h2 id="s2">2. Cole o refrão</h2>
        <p className="song__note">Só o refrão, umas 4 linhas. Pegue a letra num site de letras ou no vídeo oficial.</p>
        <textarea lang="en" rows={5} value={s.chorus} onChange={(e) => save({ ...s, chorus: e.target.value })} aria-label="Refrão em inglês" />
        {s.chorus.trim() && (
          <div className="song__found" aria-live="polite">
            <h3>Lola achou {found.length ? `${found.length} molde(s)` : "nenhum molde dos episódios"}</h3>
            {found.length ? (
              <ul>
                {found.map((m) => (
                  <li key={m.en}>
                    <b lang="en">{m.en}</b> = {m.pt} <span className="song__line" lang="en">“{m.line}”</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="song__note">Tudo bem! Repare nas palavras que se repetem: o refrão sempre volta nelas.</p>
            )}
          </div>
        )}
      </section>

      <section className="song__card" aria-labelledby="s3">
        <h2 id="s3">3. Seu refrão novo</h2>
        <p className="song__note">Escreva 2 a 4 linhas suas, no mesmo clima da música, usando pelo menos um molde.</p>
        <p className="song__mold" lang="en">I want to ___ · I need to ___ · Can I ___? · ___ because ___</p>
        <textarea lang="en" rows={4} value={draft} onChange={(e) => { setDraft(e.target.value); setMsg(null); }} placeholder={"I want to dance tonight\nbecause the night is young"} aria-label="Seu refrão" />
        <button type="button" className="cartoon-btn cartoon-btn--primary" onClick={keep}>Mostrar para a Lola</button>
        {msg && <p className="song__lola-says" role="status">{msg}</p>}
        {s.mine.length > 0 && (
          <div>
            <h3>Seus refrões</h3>
            <ul className="song__mine">
              {s.mine.map((m) => <li key={m.at} lang="en">{m.text}</li>)}
            </ul>
          </div>
        )}
      </section>
    </main>
  );
}
