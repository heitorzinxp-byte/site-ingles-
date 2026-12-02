"use client";
/* eslint-disable @next/next/no-img-element -- pre-sized static cut-outs */
import Link from "next/link";
import { useEffect, useState } from "react";
import { loadSave } from "@/client/episodeSave";
import { EPISODES } from "@/content/episodes";
import type { Activity } from "@/domain/activities";
import { ACTIVITIES } from "@/domain/activities";
import type { BentoMood } from "@/domain/bentoMood";
import { CAST, type CharacterId } from "@/domain/cast";
import { HomeStation } from "@/features/home/HomeStation";
import { STATION_ROOMS } from "@/features/home/station.generated";
import { DayProgress } from "./DayProgress";
import { COPY, bentoLine } from "./copy";

export type TodayScreenProps = {
  today: string;
  streak: { current: number; best: number };
  mood: BentoMood;
  todaySeconds: number;
  fixed: Activity[];
  suggestions: Activity[];
  offline: boolean;
};

/** One line to invite each episode from the home screen. */
const INVITE: Record<number, string> = {
  1: "Kennedy chegou no Brasil e a mala dele sumiu. Bora ajudar?",
  2: "O microfone pifou e o prazo é às cinco. Bora salvar a gravação?",
  3: "Doze voluntários com fome e o almoço nem começou. Bora ajudar o Dusty?",
  4: "Um mapa antigo, uma prateleira perdida e uma porta trancada. Bora achar a antena?",
};
const ROOM_IDS = new Set(STATION_ROOMS.map((r) => r.id));

/** A face for each host, cropped from their cut-out. */
const FACE: Partial<Record<CharacterId, string>> = {
  bento: "bento/welcome", kennedy: "kennedy/curious", brothers: "gustavo/standing", roxanne: "roxanne/close", vox: "vox/close",
  maeve: "maeve/close", juno: "juno/close", kai: "kai/close", ozzie: "ozzie/close", lola: "lola/close", pemberton: "pemberton/close", static: "static/front",
};

function Row({ activity, onHot, hot }: { activity: Activity; onHot: (room: string | null) => void; hot: string | null }) {
  const host = CAST[activity.host];
  const room = ROOM_IDS.has(activity.id) ? activity.id : null;
  const face = FACE[activity.host];
  const enter = () => onHot(room);
  const leave = () => onHot(null);
  return (
    <li
      className="row"
      tabIndex={room ? 0 : undefined}
      data-hot={room !== null && hot === room ? "" : undefined}
      onMouseEnter={enter}
      onMouseLeave={leave}
      onFocus={enter}
      onBlur={leave}
    >
      <span className="row__face" aria-hidden="true">
        {face ? <img src={`/characters/${face}.webp`} alt="" /> : <span className="row__unknown">{host.name.charAt(0)}</span>}
      </span>
      <span className="row__text">
        <span className="row__title">{activity.available && activity.href ? <Link href={activity.href}>{activity.title}</Link> : activity.title}</span>
        <span className="row__host">com {host.name}</span>
      </span>
      <span className="row__status">{activity.available ? "pronta" : COPY.soon}</span>
    </li>
  );
}

export function TodayScreen({ today, streak, mood, todaySeconds, fixed, suggestions, offline }: TodayScreenProps) {
  const [hot, setHot] = useState<string | null>(null);
  const [done, setDone] = useState<number[]>([]);
  useEffect(() => setDone(EPISODES.filter((e) => loadSave(e.number)?.done).map((e) => e.number)), []);
  const next = EPISODES.find((e) => !done.includes(e.number)) ?? EPISODES[EPISODES.length - 1];
  const EPISODE = { href: `/episodio/${next.number}`, title: `Episódio ${next.number}: ${next.title}`, line: INVITE[next.number] ?? next.summary };
  const lit = ["episode", ...fixed.map((a) => a.id), ...suggestions.map((a) => a.id)].filter((id) => ROOM_IDS.has(id));

  return (
    <main className="home">
      <section className="home__station" aria-labelledby="station-name">
        <HomeStation lit={lit} hot={hot} onHot={setHot} links={{ episode: EPISODE.href }} label="A Estação Varanda. As salas acesas têm atividade hoje; o estúdio abre o episódio." />
      </section>

      <div className="home__panel">
        <header className="home__head">
          <h1 id="station-name" className="home__name">Estação Varanda</h1>
          {streak.current > 0 && (
            <span className="home__streak">
              {streak.current} {streak.current === 1 ? "dia seguido" : "dias seguidos"}
            </span>
          )}
        </header>

        <p className="home__bento" data-testid="bento-line">
          <img src="/characters/bento/welcome.webp" alt="" aria-hidden="true" />
          <span>
            <strong>Bento</strong> {bentoLine(mood, streak.current, offline)}
          </span>
        </p>

        <DayProgress day={today} todaySeconds={todaySeconds} best={streak.best} />

        <Link
          href={EPISODE.href}
          className="onair"
          onMouseEnter={() => setHot("episode")}
          onMouseLeave={() => setHot(null)}
          onFocus={() => setHot("episode")}
          onBlur={() => setHot(null)}
        >
          <span className="onair__lamp" aria-hidden="true" />
          <span className="onair__text">
            <span className="onair__title">{EPISODE.title}</span>
            <span className="onair__line">{EPISODE.line}</span>
          </span>
          <span className="onair__go">Assistir</span>
        </Link>

        <ol className="season" aria-label="Temporada 1">
          {EPISODES.map((e) => (
            <li key={e.number} data-done={done.includes(e.number) ? "" : undefined} data-next={e.number === next.number ? "" : undefined}>
              <Link href={`/episodio/${e.number}`}>
                <span className="season__n">{e.number}</span>
                <span className="season__title">{e.title}</span>
                <span className="season__state">{done.includes(e.number) ? "assistido" : e.number === next.number ? "agora" : ""}</span>
              </Link>
            </li>
          ))}
        </ol>
        <p className="home__studio"><Link href="/studio">Estúdio 2.5D: personagens, animação e cutscenes</Link></p>

        <section aria-labelledby="fixed-title" className="home__part">
          <h2 id="fixed-title">{COPY.fixedTitle}</h2>
          <p className="home__part-note">{COPY.fixedMinutes}</p>
          <ul className="rows">{fixed.map((a) => <Row key={a.id} activity={a} onHot={setHot} hot={hot} />)}</ul>
        </section>

        <section aria-labelledby="free-title" className="home__part">
          <h2 id="free-title">{COPY.freeTitle}</h2>
          <p className="home__part-note">{COPY.freeMinutes}</p>
          <ul className="rows" data-testid="free-list">
            {suggestions.map((a) => <Row key={a.id} activity={a} onHot={setHot} hot={hot} />)}
          </ul>
          <details className="home__all">
            <summary>
            <svg className="home__chevron" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2.5 7.5 6 4 9.5" /></svg>
            {COPY.seeAll}
          </summary>
            <ul className="rows rows--all" data-testid="all-list">
              {ACTIVITIES.map((a) => <Row key={a.id} activity={a} onHot={setHot} hot={hot} />)}
            </ul>
          </details>
        </section>
      </div>
    </main>
  );
}
