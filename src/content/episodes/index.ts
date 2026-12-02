import type { Episode } from "@/domain/episode/types";
import { EP01 } from "./ep01";
import { EP02 } from "./ep02";
import { EP03 } from "./ep03";
import { EP04 } from "./ep04";

export const EPISODES: Episode[] = [EP01, EP02, EP03, EP04];

export function getEpisode(n: number): Episode | null {
  return EPISODES.find((e) => e.number === n) ?? null;
}
