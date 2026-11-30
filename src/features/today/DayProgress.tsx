"use client";

import { DAILY_GOAL_SECONDS } from "@/domain/streak";
import { useActiveTimer } from "@/client/useActiveTimer";
import { COPY } from "./copy";

export function DayProgress({ todaySeconds, best }: { todaySeconds: number; best: number }) {
  const { todaySecondsPending } = useActiveTimer();
  const seconds = todaySeconds + todaySecondsPending;
  const minutes = Math.floor(seconds / 60);
  const pct = Math.min(100, (seconds / DAILY_GOAL_SECONDS) * 100);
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
