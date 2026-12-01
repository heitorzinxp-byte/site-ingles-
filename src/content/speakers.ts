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
};

export const SPEAKERS: Record<Speaker, SpeakerInfo> = {
  bento: { name: "Bento", art: "bento", defaultPose: "welcome", height: 1.6, color: "#ffd84d", voice: { lang: "en-US", pitch: 0.95, rate: 1 } },
  kennedy: { name: "Kennedy", art: "kennedy", defaultPose: "curious", height: 1.7, color: "#7ec8ff", voice: { lang: "en-US", pitch: 1.1, rate: 1 } },
  paulo: { name: "Paulo", art: "paulo", defaultPose: "standing", height: 1.34, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.5, rate: 1.05 } },
  mario: { name: "Mario", art: "mario", defaultPose: "standing", height: 1.6, color: "#b79cff", voice: { lang: "en-US", pitch: 1.25, rate: 1 } },
  gustavo: { name: "Gustavo", art: "gustavo", defaultPose: "standing", height: 1.68, color: "#5fd3c4", voice: { lang: "en-US", pitch: 1, rate: 0.95 } },
  kai: { name: "Kai Lani", art: "kai", defaultPose: "front", height: 1.66, color: "#ffb3d1", voice: { lang: "en-US", pitch: 1.15, rate: 0.92 } },
  roxanne: { name: "Roxanne", art: "roxanne", defaultPose: "front", height: 1.7, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.05, rate: 1 } },
  vox: { name: "Vox", art: "vox", defaultPose: "front", height: 1.72, color: "#b79cff", voice: { lang: "en-GB", pitch: 0.9, rate: 0.95 } },
  maeve: { name: "Maeve", art: "maeve", defaultPose: "front", height: 1.66, color: "#5fd3c4", voice: { lang: "en-GB", pitch: 1.15, rate: 1 } },
  juno: { name: "Juno", art: "juno", defaultPose: "front", height: 1.62, color: "#7ec8ff", voice: { lang: "en-US", pitch: 1.2, rate: 1 } },
  ozzie: { name: "Ozzie", art: "ozzie", defaultPose: "front", height: 1.64, color: "#ffd84d", voice: { lang: "en-GB", pitch: 1, rate: 1.05 } },
  lola: { name: "Lola Reyes", art: "lola", defaultPose: "front", height: 1.64, color: "#ff8a6b", voice: { lang: "en-US", pitch: 1.15, rate: 1 } },
  pemberton: { name: "Mr. Pemberton", art: "pemberton", defaultPose: "front", height: 1.74, color: "#b79cff", voice: { lang: "en-GB", pitch: 0.8, rate: 0.9 } },
  worker: { name: "Funcionário do balcão", art: null, defaultPose: "", height: 0, color: "#dfe6ee", voice: { lang: "en-US", pitch: 0.85, rate: 0.95 } },
  recording: { name: "Gravação", art: null, defaultPose: "", height: 0, color: "#dfe6ee", voice: { lang: "en-US", pitch: 0.8, rate: 0.95 } },
};
