import type { PlaceId } from "@/domain/episode/types";

/**
 * Light background music, made live with Web Audio (no files, no licences).
 * Each place has its own mood: chords, tempo and a plucked instrument over a soft pad.
 * The music dips while a character speaks (duck) so the English stays clear.
 */
type Mood = { bpm: number; root: number; chords: number[][]; pattern: number[]; pluck: OscillatorType; bright: number };

const MAJ7 = [0, 4, 7, 11], MIN7 = [0, 3, 7, 10], ADD9 = [0, 4, 7, 14], SUS = [0, 5, 7, 12];
const shift = (c: number[], n: number) => c.map((x) => x + n);

const MOODS: Record<PlaceId, Mood> = {
  // the bus station: airy, curious, a little lost
  rodoviaria: { bpm: 84, root: 57, chords: [ADD9, shift(SUS, 5), shift(MIN7, 2), shift(ADD9, -3)], pattern: [0, 2, 1, 3, -1, 2, -1, 1], pluck: "sine", bright: 1800 },
  balcao: { bpm: 80, root: 55, chords: [MAJ7, shift(MIN7, 2), shift(MAJ7, 5), shift(SUS, 7)], pattern: [0, -1, 2, -1, 1, -1, 3, -1], pluck: "sine", bright: 1600 },
  portao13: { bpm: 88, root: 57, chords: [ADD9, shift(MAJ7, 5), shift(MIN7, 9), shift(SUS, 7)], pattern: [0, 2, 3, 2, 1, -1, 2, -1], pluck: "sine", bright: 2000 },
  // the porch: warm, bossa-ish evening
  varanda: { bpm: 76, root: 53, chords: [MAJ7, shift(MIN7, 2), shift(MIN7, 4), shift(MAJ7, 5)], pattern: [0, -1, 2, 1, -1, 3, 2, -1], pluck: "triangle", bright: 1400 },
  // the studio: soft lo-fi keys
  estudio: { bpm: 72, root: 50, chords: [MIN7, shift(MAJ7, 3), shift(MIN7, 5), shift(MAJ7, 8)], pattern: [0, -1, -1, 2, -1, 1, -1, 3], pluck: "sine", bright: 1200 },
  // the old room: dusty mystery, sparse
  sala: { bpm: 66, root: 50, chords: [MIN7, shift(MIN7, 5), shift(MAJ7, 3), shift(SUS, 7)], pattern: [0, -1, -1, -1, 2, -1, -1, 3], pluck: "sine", bright: 1000 },
  // the library: hushed, curious, a page turning
  biblioteca: { bpm: 70, root: 52, chords: [ADD9, shift(MIN7, 4), shift(MAJ7, 5), shift(SUS, 2)], pattern: [0, -1, 2, -1, -1, 3, -1, 1], pluck: "sine", bright: 1300 },
  // the kitchen: cheerful and bouncy
  cozinha: { bpm: 100, root: 55, chords: [ADD9, shift(MAJ7, 5), shift(ADD9, 7), shift(MAJ7, 5)], pattern: [0, 2, 1, 2, 3, 2, 1, 2], pluck: "triangle", bright: 2200 },
};

const LEVEL = 0.07;
const DUCKED = 0.025;
let ctx: AudioContext | null = null;
let master: GainNode | null = null;
let timer: ReturnType<typeof setInterval> | null = null;
let playing: PlaceId | null = null;
let speaking = false;

const hz = (midi: number) => 440 * 2 ** ((midi - 69) / 12);

function note(out: AudioNode, at: number, midi: number, len: number, type: OscillatorType, peak: number, attack: number) {
  const c = ctx!;
  const o = c.createOscillator();
  const g = c.createGain();
  o.type = type;
  o.frequency.value = hz(midi);
  g.gain.setValueAtTime(0, at);
  g.gain.linearRampToValueAtTime(peak, at + attack);
  g.gain.exponentialRampToValueAtTime(0.0001, at + len);
  o.connect(g).connect(out);
  o.start(at);
  o.stop(at + len + 0.05);
}

export function playMusic(place: PlaceId): void {
  if (typeof window === "undefined" || playing === place) return;
  stopMusic();
  const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return;
  ctx ??= new AC();
  void ctx.resume();
  const mood = MOODS[place];
  master = ctx.createGain();
  master.gain.setValueAtTime(0, ctx.currentTime);
  master.gain.linearRampToValueAtTime(speaking ? DUCKED : LEVEL, ctx.currentTime + 2);
  const tone = ctx.createBiquadFilter();
  tone.type = "lowpass";
  tone.frequency.value = mood.bright;
  tone.connect(master).connect(ctx.destination);
  playing = place;
  const step = 60 / mood.bpm / 2; // eighth notes
  let n = 0;
  let next = ctx.currentTime + 0.1;
  const out = tone;
  timer = setInterval(() => {
    const c = ctx!;
    while (next < c.currentTime + 0.4) {
      const bar = Math.floor(n / 8) % mood.chords.length;
      const chord = mood.chords[bar].map((x) => x + mood.root);
      if (n % 8 === 0) {
        for (const m of chord) note(out, next, m - 12, step * 8.5, "sine", 0.05, 0.6);
        note(out, next, chord[0] - 24, step * 7, "triangle", 0.12, 0.05);
      }
      const p = mood.pattern[n % 8];
      if (p >= 0) note(out, next, chord[p % chord.length] + 12, step * 3, mood.pluck, 0.07, 0.008);
      n++;
      next += step;
    }
  }, 100);
}

export function stopMusic(): void {
  if (timer) clearInterval(timer);
  timer = null;
  playing = null;
  if (ctx && master) {
    const m = master;
    m.gain.cancelScheduledValues(ctx.currentTime);
    m.gain.setTargetAtTime(0, ctx.currentTime, 0.3);
    setTimeout(() => m.disconnect(), 1500);
  }
  master = null;
}

/** Lowers the music while a line is spoken, and brings it back after. */
export function duck(on: boolean): void {
  speaking = on;
  if (!ctx || !master) return;
  master.gain.cancelScheduledValues(ctx.currentTime);
  master.gain.setTargetAtTime(on ? DUCKED : LEVEL, ctx.currentTime, on ? 0.08 : 0.6);
}
