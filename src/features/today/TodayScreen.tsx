"use client";
/* eslint-disable @next/next/no-img-element -- pre-sized static cut-outs */
import Link from "next/link";
import { useState } from "react";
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

const EPISODE = { href: "/episodio/1", title: "Episódio 1: A mala errada", line: "Kennedy chegou no Brasil e a mala dele sumiu. Bora ajudar?" };
const ROOM_IDS = new Set(STATION_ROOMS.map((r) => r.id));

/** A face for each host, cropped from their cut-out. */
const FACE: Partial<Record<CharacterId, string>> = {
  bento: "bento/welcome", kennedy: "kennedy/curious", brothers: "gustavo/standing", roxanne: "roxanne/close", vox: "vox/close",
  maeve: "maeve/close", juno: "juno/close", kai: "kai/close", ozzie: "ozzie/close", lola: "lola/close", pemberton: "pemberton/close",
};

function Row({ activity, onHot, hot }: { activity: Activity; onHot: (room: string | null) => void; hot: string | null }) {
  const host = CAST[activity.host];
  const room = ROOM_IDS.has(activity.id) ? activity.id : null;
  const face = FACE[activity.host];
  return (
    <li
      className="row"
      data-hot={room !== null && hot === room ? "" : undefined}
      data-testid={undefined}
      onMouseEnter={() => onHot(room)}
      onMouseLeave={() => onHot(null)}
    >
      <span className="row__face" aria-hidden="true">
        {face ? <img src={`/characters/${face}.webp`} alt="" /> : <span className="row__unknown">?</span>}
      </span>
      <span className="row__text">
        <span className="row__title">{activity.title}</span>
        <span className="row__host">com {host.name}</span>
      </span>
      {room ? (
        <button type="button" className="row__where" onFocus={() => onHot(room)} onBlur={() => onHot(null)} onClick={() => onHot(room)}>
          {activity.available ? "abrir" : COPY.soon}
          <span className="sr-only">, mostrar a sala de {host.name} na estação</span>
        </button>
      ) : (
        <span className="row__where row__where--plain">{activity.available ? "abrir" : COPY.soon}</span>
      )}
    </li>
  );
}

export function TodayScreen({ today, streak, mood, todaySeconds, fixed, suggestions, offline }: TodayScreenProps) {
  const [hot, setHot] = useState<string | null>(null);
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
            <summary>{COPY.seeAll}</summary>
            <ul className="rows rows--all" data-testid="all-list">
              {ACTIVITIES.map((a) => <Row key={a.id} activity={a} onHot={setHot} hot={hot} />)}
            </ul>
          </details>
        </section>
      </div>
    </main>
  );
}
