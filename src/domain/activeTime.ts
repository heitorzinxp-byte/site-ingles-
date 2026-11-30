import { nextMidnight, toStudyDay } from "./day";

export const ACTIVE_WINDOW_MS = 120_000;

export type ActiveState = { lastTick: number; lastInteraction: number; visible: boolean };
export type Earned = { day: string; seconds: number };

/**
 * Seconds of real study since the last tick, split by São Paulo day.
 * Time only counts while the tab is visible and there was an interaction
 * in the last ACTIVE_WINDOW_MS.
 */
export function tick(state: ActiveState, now: number): { state: ActiveState; earned: Earned[] } {
  const next = { ...state, lastTick: now };
  if (!state.visible || now <= state.lastTick) return { state: next, earned: [] };

  const end = Math.min(now, state.lastInteraction + ACTIVE_WINDOW_MS);
  const earned: Earned[] = [];
  let from = state.lastTick;
  while (from < end) {
    const cut = Math.min(end, nextMidnight(from));
    // Count whole-second boundaries crossed, so sub-second ticks never lose time.
    const seconds = Math.floor(cut / 1000) - Math.floor(from / 1000);
    if (seconds > 0) earned.push({ day: toStudyDay(new Date(from)), seconds });
    from = cut;
  }
  return { state: next, earned };
}
