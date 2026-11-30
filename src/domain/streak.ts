import { daysBetween } from "./day";

export const MIN_STUDY_SECONDS = 60;
export const DAILY_GOAL_SECONDS = 3600;
/** Two study days at most this far apart still belong to the same streak (one free day off). */
const MAX_GAP_DAYS = 2;

export type DayTotal = { day: string; seconds: number };

export function computeStreak(
  totals: DayTotal[],
  today: string,
): { current: number; best: number; studiedToday: boolean } {
  const days = [...new Set(totals.filter((t) => t.seconds >= MIN_STUDY_SECONDS && t.day <= today).map((t) => t.day))].sort();
  if (days.length === 0) return { current: 0, best: 0, studiedToday: false };

  let best = 1;
  let run = 1;
  for (let i = 1; i < days.length; i++) {
    run = daysBetween(days[i - 1], days[i]) <= MAX_GAP_DAYS ? run + 1 : 1;
    best = Math.max(best, run);
  }

  const last = days[days.length - 1];
  const current = daysBetween(last, today) <= MAX_GAP_DAYS ? run : 0;
  return { current, best, studiedToday: last === today };
}
