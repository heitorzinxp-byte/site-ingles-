import type { Friend } from "@/domain/episode/types";

/** Per-device episode progress. Kept small so it can move to Supabase later without changing its shape. */
export type EpisodeSave = {
  scene: number;
  done: boolean;
  friendship: Partial<Record<Friend, number>>;
  decisions: Record<string, number>;
};

export const SAVE_PREFIX = "varanda:episodio:";

function storage(): Storage | null {
  try {
    return typeof window === "undefined" ? null : window.localStorage;
  } catch {
    return null;
  }
}

export function loadSave(episode: number): EpisodeSave | null {
  try {
    const raw = storage()?.getItem(SAVE_PREFIX + episode);
    if (!raw) return null;
    const s = JSON.parse(raw) as EpisodeSave;
    return typeof s.scene === "number" ? s : null;
  } catch {
    return null;
  }
}

export function writeSave(episode: number, save: EpisodeSave): void {
  try {
    storage()?.setItem(SAVE_PREFIX + episode, JSON.stringify(save));
  } catch {
    /* private mode or full storage: progress just isn't kept on this device */
  }
}

/** Friendship across every saved episode on this device. */
export function totalFriendship(): Partial<Record<Friend, number>> {
  const total: Partial<Record<Friend, number>> = {};
  const st = storage();
  if (!st) return total;
  try {
    for (let i = 0; i < st.length; i++) {
      const key = st.key(i);
      if (!key?.startsWith(SAVE_PREFIX)) continue;
      const s = loadSave(Number(key.slice(SAVE_PREFIX.length)));
      for (const [who, n] of Object.entries(s?.friendship ?? {}) as [Friend, number][]) total[who] = (total[who] ?? 0) + n;
    }
  } catch {
    /* ignore */
  }
  return total;
}
