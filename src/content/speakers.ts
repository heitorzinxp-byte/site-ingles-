import type { Speaker } from "@/domain/episode/types";

export type SpeakerInfo = {
  name: string;
  /** Folder in public/characters, or null for voices with no art yet. */
  art: string | null;
  defaultPose: string;
  /** Height on stage, in metres of the toy theatre. */
  height: number;
  color: string;
  voice: { lang: "en-US" | "en-GB"; pitch: number; rate: number };
  /** ElevenLabs voice used for the recorded lines (see docs/vozes.md). */
  eleven?: { id: string; name: string };
};

export const SPEAKERS: Record<Speaker, SpeakerInfo> = {
  bento: { name: "Bento", art: "bento", defaultPose: "welcome", height: 1.75, color: "#ffd84d", voice: { lang: "en-US", pitch: 0.95, rate: 1 }, eleven: { id: "2vQLUR1NaM9IwzJcTSW8", name: "Saulo - Warm Brazilian Storyteller" } },
  kennedy: { name: "Kennedy", art: "kennedy", defaultPose: "curious", height: 1.7, color: "#7ec8ff", voice: { lang: "en-US", pitch: 1.1, rate: 1 }, eleven: { id: "xsYWBkbz4Rx81JLaT6yH", name: "Jeffery S - Cool, Expressive & Excited" } },
  paulo: { name: "Paulo", art: "paulo", defaultPose: "standing", height: 1.35, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.5, rate: 1.05 }, eleven: { id: "XjGYkUkzth8BPs29fmcV", name: "Teddy Twinkle - Cute Cartoon Boy" } },
  mario: { name: "Mario", art: "mario", defaultPose: "standing", height: 1.45, color: "#b79cff", voice: { lang: "en-US", pitch: 1.25, rate: 1 }, eleven: { id: "Ke48uAiVVsH3M4p3eph9", name: "Mark - Eager and Bright Kid" } },
  gustavo: { name: "Gustavo", art: "gustavo", defaultPose: "standing", height: 1.7, color: "#5fd3c4", voice: { lang: "en-US", pitch: 1, rate: 0.95 }, eleven: { id: "Whez8hBysHW6IVGRgjGA", name: "Killian - Clear, Warm, Upbeat" } },
  kai: { name: "Kai Lani", art: "kai", defaultPose: "front", height: 1.79, color: "#ffb3d1", voice: { lang: "en-US", pitch: 1.15, rate: 0.92 }, eleven: { id: "Rg4XV3qXKlY47ziGnBjL", name: "Mike Deez" } },
  roxanne: { name: "Roxanne", art: "roxanne", defaultPose: "front", height: 1.54, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.05, rate: 1 } },
  vox: { name: "Vox", art: "vox", defaultPose: "front", height: 1.72, color: "#b79cff", voice: { lang: "en-GB", pitch: 0.9, rate: 0.95 } },
  maeve: { name: "Maeve", art: "maeve", defaultPose: "front", height: 1.66, color: "#5fd3c4", voice: { lang: "en-GB", pitch: 1.15, rate: 1 } },
  juno: { name: "Juno", art: "juno", defaultPose: "front", height: 1.7, color: "#7ec8ff", voice: { lang: "en-US", pitch: 1.2, rate: 1 } },
  ozzie: { name: "Ozzie", art: "ozzie", defaultPose: "front", height: 1.85, color: "#ffd84d", voice: { lang: "en-GB", pitch: 1, rate: 1.05 } },
  lola: { name: "Lola Reyes", art: "lola", defaultPose: "front", height: 1.71, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.15, rate: 1 } },
  pemberton: { name: "Mr. Pemberton", art: "pemberton", defaultPose: "front", height: 1.87, color: "#b79cff", voice: { lang: "en-GB", pitch: 0.8, rate: 0.9 }, eleven: { id: "Qnp3tqhQHIbPOCt45v0T", name: "Giles - Aristocratic British Narrator" } },
  static: { name: "Static", art: "static", defaultPose: "front", height: 1.58, color: "#e9c27a", voice: { lang: "en-US", pitch: 1.15, rate: 1.05 } },
  dusty: { name: "Dusty", art: null, defaultPose: "", height: 0, color: "#e9a35c", voice: { lang: "en-US", pitch: 0.85, rate: 0.95 } },
  worker: { name: "Funcionário do balcão", art: null, defaultPose: "", height: 0, color: "#dfe6ee", voice: { lang: "en-US", pitch: 0.85, rate: 0.95 }, eleven: { id: "My3hwbR7YfcS0UqtIcVX", name: "Ford" } },
  recording: { name: "Gravação", art: null, defaultPose: "", height: 0, color: "#dfe6ee", voice: { lang: "en-US", pitch: 0.8, rate: 0.95 }, eleven: { id: "p0Gik0TBCfzjohLCb7Mr", name: "Andrew - Fifties Announcer" } },
};
