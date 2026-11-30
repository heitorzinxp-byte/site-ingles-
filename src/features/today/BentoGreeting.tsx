import type { BentoMood } from "@/domain/bentoMood";
import { BENTO_POSE, CharacterArt } from "@/ui/CharacterArt";
import { bentoLine } from "./copy";

export function BentoGreeting({ mood, streak, offline }: { mood: BentoMood; streak: number; offline: boolean }) {
  const pose = offline ? BENTO_POSE.WELCOME : BENTO_POSE[mood];
  return (
    <div className="greeting">
      <p className="greeting__bubble">{bentoLine(mood, streak, offline)}</p>
      <CharacterArt id="bento" pose={pose} size={460} className="greeting__bento" />
    </div>
  );
}
