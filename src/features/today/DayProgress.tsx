"use client";

import { DAILY_GOAL_SECONDS } from "@/domain/streak";
import { toStudyDay } from "@/domain/day";
import { useActiveTimer } from "@/client/useActiveTimer";
import { COPY } from "./copy";

/** `todaySeconds` is the server's total for `day` when the page loaded. */
export function DayProgress({ day, todaySeconds, best }: { day: string; todaySeconds: number; best: number }) {
  const { earnedToday } = useActiveTimer();
  const now = toStudyDay(new Date());
  const seconds = (now === day ? todaySeconds : 0) + earnedToday(now);
  const minutes = Math.floor(seconds / 60);
  const raw = Math.min(100, (seconds / DAILY_GOAL_SECONDS) * 100);
  const pct = raw < 1 ? 0 : raw; // a sliver under 1% reads as a glitch, not progress
  return (
    <div className="progress">
      <div className="progress__track" role="progressbar" aria-valuemin={0} aria-valuemax={60} aria-valuenow={Math.min(60, minutes)} aria-label="Minutos estudados hoje">
        <div className="progress__fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="progress__meta">
        <span>{COPY.progress(Math.min(minutes, 999))}</span>
        {best > 0 && <span>recorde: {best} {best === 1 ? "dia" : "dias"}</span>}
      </div>
    </div>
  );
}
