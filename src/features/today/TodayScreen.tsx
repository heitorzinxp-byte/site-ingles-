import Link from "next/link";
import type { Activity } from "@/domain/activities";
import { CharacterArt } from "@/ui/CharacterArt";
import { ACTIVITIES } from "@/domain/activities";
import type { BentoMood } from "@/domain/bentoMood";
import { ActivityCard } from "./ActivityCard";
import { BentoGreeting } from "./BentoGreeting";
import { DayProgress } from "./DayProgress";
import { COPY } from "./copy";

export type TodayScreenProps = {
  today: string;
  streak: { current: number; best: number };
  mood: BentoMood;
  todaySeconds: number;
  fixed: Activity[];
  suggestions: Activity[];
  offline: boolean;
};

export function TodayScreen({ today, streak, mood, todaySeconds, fixed, suggestions, offline }: TodayScreenProps) {
  return (
    <main className="today">
      <header className="today__bar">
        <span className="today__logo display">Bora, bicho!</span>
        {streak.current > 0 && <span className="chip">{streak.current} {streak.current === 1 ? "dia" : "dias"} seguidos</span>}
      </header>

      <section className="today__hero panel panel--sky" aria-label="Bento">
        <BentoGreeting mood={mood} streak={streak.current} offline={offline} />
        <DayProgress day={today} todaySeconds={todaySeconds} best={streak.best} />
      </section>

      <Link href="/episodio/1" className="today__episode panel">
        <CharacterArt id="kennedy" pose="confused" size={150} decorative className="today__episode-art" />
        <span className="today__episode-text">
          <span className="today__episode-kicker">Episódio de hoje</span>
          <span className="today__episode-title display">Episódio 1: A mala errada</span>
          <span>Kennedy chegou no Brasil e a mala sumiu. Bora ajudar?</span>
        </span>
        <span className="cartoon-btn cartoon-btn--primary today__episode-cta">Assistir</span>
      </Link>

      <div className="today__plan">
        <section aria-labelledby="fixed-title">
          <div className="today__heading">
            <h2 id="fixed-title">{COPY.fixedTitle}</h2>
            <span>{COPY.fixedMinutes}</span>
          </div>
          <div className="today__fixed">
            {fixed.map((a, i) => (
              <ActivityCard key={a.id} activity={a} index={i} />
            ))}
          </div>
        </section>

        <section aria-labelledby="free-title">
          <div className="today__heading">
            <h2 id="free-title">{COPY.freeTitle}</h2>
            <span>{COPY.freeMinutes}</span>
          </div>
          <div className="today__free">
            {suggestions.map((a, i) => (
              <ActivityCard key={a.id} activity={a} index={i + 2} size="small" testId="free-activity" />
            ))}
          </div>
          <details className="today__all">
            <summary className="cartoon-btn cartoon-btn--secondary">{COPY.seeAll}</summary>
            <div className="today__all-grid">
              {ACTIVITIES.map((a, i) => (
                <ActivityCard key={a.id} activity={a} index={i} size="small" testId="all-activity" />
              ))}
            </div>
          </details>
        </section>
      </div>
    </main>
  );
}
