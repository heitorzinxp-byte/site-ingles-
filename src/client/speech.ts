import { SPEAKERS } from "@/content/speakers";
import type { Speaker } from "@/domain/episode/types";

/** Browser text-to-speech for now; ElevenLabs voices can replace it per line later. */

export function canSpeak(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window && typeof SpeechSynthesisUtterance !== "undefined";
}

function hash(s: string): number {
  let h = 2166136261;
  for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return h >>> 0;
}

/** Spreads speakers over the installed voices of their accent so two characters rarely share one. */
export function pickVoice(voices: SpeechSynthesisVoice[], lang: string, who: string): SpeechSynthesisVoice | null {
  const exact = voices.filter((v) => v.lang.replace("_", "-").toLowerCase() === lang.toLowerCase());
  const english = voices.filter((v) => v.lang.toLowerCase().startsWith("en"));
  const pool = exact.length ? exact : english;
  if (!pool.length) return null;
  return pool[hash(who) % pool.length];
}

export function stopSpeaking(): void {
  if (canSpeak()) window.speechSynthesis.cancel();
}

/** Speaks a line in the character's voice. Resolves when it ends, is cut, or speech is unavailable. */
export function speak(who: Speaker, text: string, opts: { slow?: boolean } = {}): Promise<void> {
  if (!canSpeak()) return Promise.resolve();
  const synth = window.speechSynthesis;
  synth.cancel();
  const { voice } = SPEAKERS[who];
  const u = new SpeechSynthesisUtterance(text);
  u.lang = voice.lang;
  u.pitch = voice.pitch;
  u.rate = voice.rate * (opts.slow ? 0.7 : 1);
  const v = pickVoice(synth.getVoices(), voice.lang, who);
  if (v) u.voice = v;
  return new Promise((resolve) => {
    u.onend = () => resolve();
    u.onerror = () => resolve();
    synth.speak(u);
  });
}
