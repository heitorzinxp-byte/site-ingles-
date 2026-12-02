import { duck } from "./music";
import type { Speaker } from "@/domain/episode/types";
import { speak as speakBrowser, stopSpeaking as stopBrowser } from "./speech";

/**
 * Voices: each line has a recorded ElevenLabs file at /audio/ep<NN>/<lineKey>.mp3.
 * When a file is missing (a line not recorded yet), the browser voice reads it instead.
 */

/** FNV-1a 32-bit over 'who|text'. Must match line_key in scripts/split_lines.py. */
export function lineKey(who: string, text: string): string {
  let h = 0x811c9dc5;
  for (const byte of new TextEncoder().encode(`${who}|${text}`)) {
    h ^= byte;
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return `${who}-${h.toString(16).padStart(8, "0")}`;
}

export function audioUrl(episode: number, who: string, text: string): string {
  return `/audio/ep${String(episode).padStart(2, "0")}/${lineKey(who, text)}.mp3`;
}

let current: HTMLAudioElement | null = null;

/** Lines already fetched into memory, so a line starts the moment it appears. */
const cache = new Map<string, HTMLAudioElement>();

function audioFor(url: string): HTMLAudioElement {
  let audio = cache.get(url);
  if (!audio) {
    audio = new Audio(url);
    audio.preload = "auto";
    cache.set(url, audio);
  }
  return audio;
}
let token = 0;

export function stopVoice(): void {
  token++;
  if (current) {
    current.pause();
    current = null;
  }
  stopBrowser();
  duck(false);
}

/** Plays the recorded line; slow mode lowers the playback rate and keeps the pitch. */
export function playLine(episode: number, who: Speaker, text: string, opts: { slow?: boolean } = {}): Promise<void> {
  stopVoice();
  const mine = token;
  if (typeof Audio === "undefined") return speakBrowser(who, text, opts);
  const audio = audioFor(audioUrl(episode, who, text));
  audio.currentTime = 0;
  audio.playbackRate = opts.slow ? 0.75 : 1;
  audio.preservesPitch = true;
  current = audio;
  duck(true);
  const done = new Promise<void>((resolve) => {
    const fallback = () => {
      if (mine !== token) return resolve();
      current = null;
      void speakBrowser(who, text, opts).then(resolve);
    };
    audio.onended = () => resolve();
    audio.onerror = fallback;
    audio.play().catch((err: unknown) => {
      // NotAllowedError: the browser blocked sound before any click; nothing to fall back to
      if (err instanceof DOMException && err.name === "NotAllowedError") resolve();
      else fallback();
    });
  });
  return done.finally(() => {
    if (mine === token) duck(false);
  });
}

/** Fetches the lines into memory ahead of time so each one plays the moment it appears. */
export function preloadLines(episode: number, lines: { who: string; en: string }[]): void {
  if (typeof Audio === "undefined") return;
  for (const l of lines) {
    const url = audioUrl(episode, l.who, l.en);
    if (cache.has(url)) continue;
    audioFor(url).load();
  }
}
