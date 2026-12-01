import type { Episode } from "@/domain/episode/types";
import { EP01 } from "./ep01";

export const EPISODES: Episode[] = [EP01];

export function getEpisode(n: number): Episode | null {
  return EPISODES.find((e) => e.number === n) ?? null;
}
