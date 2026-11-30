import type { Activity } from "@/domain/activities";
import { CAST } from "@/domain/cast";
import { CharacterArt } from "@/ui/CharacterArt";
import { COPY } from "./copy";

const TONES = ["mint", "coral", "sky", "grape", "sun"] as const;

export function ActivityCard({ activity, index, size = "big", testId }: { activity: Activity; index: number; size?: "big" | "small"; testId?: string }) {
  const host = CAST[activity.host];
  return (
    <article className={`activity activity--${size} ${activity.available ? "" : "activity--soon"}`.trim()} data-testid={testId}>
      <div className={`activity__host tone--${TONES[index % TONES.length]}`}>
        <CharacterArt id={activity.host} size={size === "big" ? 112 : 64} decorative />
      </div>
      <div className="activity__text">
        <h3>{activity.title}</h3>
        <p>com {host.name}</p>
        {!activity.available && size === "small" && <span className="activity__badge activity__badge--inline">{COPY.soon}</span>}
      </div>
      {!activity.available && size === "big" && <span className="activity__badge">{COPY.soon}</span>}
    </article>
  );
}
