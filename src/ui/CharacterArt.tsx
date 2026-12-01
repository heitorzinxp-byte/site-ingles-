/* eslint-disable @next/next/no-img-element -- pre-sized static WebP poses; next/image adds nothing here */
import { CAST, type CharacterId } from "@/domain/cast";
import type { BentoMood } from "@/domain/bentoMood";

export const BENTO_POSE: Record<BentoMood, string> = {
  WELCOME: "welcome",
  MISSED_YOU: "missed-you",
  PROUD: "proud",
  CHEERING: "cheering",
};

const DEFAULT_POSE: Partial<Record<CharacterId, string>> = {
  bento: "welcome",
  kennedy: "curious",
  roxanne: "front",
  vox: "front",
  maeve: "front",
  juno: "front",
  kai: "front",
  ozzie: "front",
  lola: "front",
  pemberton: "front",
  static: "front",
};

/** The brothers' real heights relative to Gustavo, from their approved lineup. */
const BROTHERS = [
  { key: "paulo", name: "Paulo", scale: 0.8 },
  { key: "mario", name: "Mario", scale: 0.96 },
  { key: "gustavo", name: "Gustavo", scale: 1 },
] as const;

type Props = { id: CharacterId; pose?: string; size: number; className?: string; decorative?: boolean };

export function CharacterArt({ id, pose, size, className = "", decorative = false }: Props) {
  const member = CAST[id];

  if (member.art !== "approved") {
    return (
      <figure className={`character-art character-art--pending ${className}`.trim()} style={{ height: size }}>
        <svg viewBox="0 0 100 140" aria-hidden="true" style={{ height: size * 0.72 }}>
          <circle cx="50" cy="34" r="24" fill="var(--ink)" />
          <path d="M14 140 Q14 70 50 66 Q86 70 86 140 Z" fill="var(--ink)" />
          <text x="50" y="44" textAnchor="middle" fontSize="28" fill="var(--paper)" fontFamily="var(--font-lilita)">?</text>
        </svg>
        <figcaption>
          <strong>{member.name}</strong>
          <span>chegando em breve</span>
        </figcaption>
      </figure>
    );
  }

  if (id === "brothers") {
    return (
      <div className={`character-art character-art--group ${className}`.trim()} style={{ height: size }}>
        {BROTHERS.map((b) => (
          <img
            key={b.key}
            src={`/characters/${b.key}/${pose ?? "standing"}.webp`}
            alt={decorative ? "" : b.name}
            style={{ height: size * b.scale }}
            draggable={false}
          />
        ))}
      </div>
    );
  }

  const file = pose ?? DEFAULT_POSE[id] ?? "welcome";
  return (
    <img
      className={`character-art ${className}`.trim()}
      src={`/characters/${id}/${file}.webp`}
      alt={decorative ? "" : member.name}
      style={{ height: size }}
      draggable={false}
    />
  );
}
