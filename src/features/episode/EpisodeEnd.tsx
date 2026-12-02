"use client";
/* eslint-disable @next/next/no-img-element -- static cut-outs */
import Link from "next/link";
import type { Word } from "@/domain/words";
import { playLine } from "@/client/voice";
import { SPEAKERS } from "@/content/speakers";
import type { PlayerState } from "@/domain/episode/engine";
import type { Episode, Friend } from "@/domain/episode/types";

export function EpisodeEnd({ episode, state, onReplay, words = [], onUnmark }: { episode: Episode; state: PlayerState; onReplay: () => void; words?: Word[]; onUnmark?: (en: string) => void }) {
  const friends = Object.entries(state.friendship).filter(([, n]) => (n ?? 0) > 0) as [Friend, number][];
  return (
    <main className="ep ep--end">
      <div className="end">
        <header className="end__head">
          <p className="intro__kicker">Fim do episódio {episode.number}</p>
          <h1 className="intro__title">{episode.title}</h1>
          <p className="end__achievement">{episode.achievement}</p>
        </header>

        {friends.length > 0 && (
          <section className="end__block" aria-labelledby="end-friends">
            <h2 id="end-friends">Quem vai lembrar de você</h2>
            <ul className="end__friends">
              {friends.map(([who, n]) => {
                const info = SPEAKERS[who];
                return (
                  <li key={who}>
                    <img src={`/characters/${info.art}/${info.defaultPose}.webp`} alt="" />
                    <span><strong>{info.name}</strong> +{n} de amizade</span>
                  </li>
                );
              })}
            </ul>
          </section>
        )}

        <section className="end__block" aria-labelledby="end-words">
          <h2 id="end-words">Palavras novas</h2>
          <ul className="end__words">
            {episode.vocab.map((v) => (
              <li key={v.term}>
                <button type="button" className="icon-btn" onClick={() => playLine(episode.number, "bento", v.term)} aria-label={`Ouvir ${v.term}`}>Ouvir</button>
                <span lang="en">{v.term}</span>
                <span className="end__pt">{v.pt}</span>
              </li>
            ))}
          </ul>
        </section>

        {words.length > 0 && (
          <section className="end__block" aria-labelledby="end-marked">
            <h2 id="end-marked">Palavras que você marcou</h2>
            <ul className="end__words end__marked">
              {words.map((w) => (
                <li key={w.key}>
                  <button type="button" className="icon-btn" onClick={() => playLine(episode.number, "bento", w.en)} aria-label={`Ouvir ${w.en}`}>Ouvir</button>
                  <span lang="en"><b>{w.en}</b> · “{w.line}”</span>
                  <span className="end__pt">
                    {w.pt ? `${w.pt} · ` : ""}{w.linePt}
                    <em className="end__state">{w.learned ? " · aprendida" : ` · em revisão (${w.streak}/3 acertos)`}</em>
                  </span>
                  {w.learned && onUnmark && <button type="button" className="link-btn" onClick={() => onUnmark(w.en)}>Tirar da lista</button>}
                </li>
              ))}
            </ul>
            <p className="end__hint">As que ainda não ficaram voltam numa pergunta ou outra nos próximos episódios, até você acertar três vezes seguidas.</p>
          </section>
        )}

        <section className="end__block" aria-labelledby="end-review">
          <h2 id="end-review">Para revisar amanhã com a Kai</h2>
          <ul className="end__review">
            {episode.review.map((r) => (
              <li key={r.item}>
                <strong lang="en">{r.item}</strong>
                <span lang="en">{r.example}</span>
              </li>
            ))}
          </ul>
        </section>

        <section className="end__hook" aria-labelledby="end-hook">
          <h2 id="end-hook">No próximo episódio</h2>
          <p>{episode.hook}</p>
        </section>

        <div className="intro__actions">
          <Link href="/" className="cartoon-btn cartoon-btn--primary">Voltar para a Varanda</Link>
          <button type="button" className="cartoon-btn cartoon-btn--secondary" onClick={onReplay}>Assistir de novo</button>
        </div>
      </div>
    </main>
  );
}
