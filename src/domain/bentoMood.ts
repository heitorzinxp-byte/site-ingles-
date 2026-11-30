import { daysBetween } from "./day";
import { DAILY_GOAL_SECONDS, MIN_STUDY_SECONDS } from "./streak";

export type BentoMood = "WELCOME" | "MISSED_YOU" | "PROUD" | "CHEERING";

/** Away this many days or more (two missed days) and Bento says he missed you. */
const MISSED_YOU_AFTER_DAYS = 3;

export function pickBentoMood(input: { today: string; lastStudyDay: string | null; todaySeconds: number }): BentoMood {
  const { today, lastStudyDay, todaySeconds } = input;
  if (todaySeconds >= DAILY_GOAL_SECONDS) return "CHEERING";
  if (todaySeconds >= MIN_STUDY_SECONDS) return "PROUD";
  if (lastStudyDay && daysBetween(lastStudyDay, today) >= MISSED_YOU_AFTER_DAYS) return "MISSED_YOU";
  return "WELCOME";
}
