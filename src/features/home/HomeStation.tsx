"use client";
import { useRouter } from "next/navigation";
import { STATION_ART, STATION_ROOMS, STATION_VIEWBOX } from "./station.generated";

type Props = {
  /** Rooms with something for today: their lamps and windows glow. */
  lit: string[];
  /** The room tied to the row the owner is pointing at, outlined in the maquette. */
  hot: string | null;
  onHot: (room: string | null) => void;
  /** Rooms that open something when clicked (today: the studio opens the episode). */
  links: Record<string, string>;
  label: string;
};

// one rule per room, switched by the words in data-lit / data-hot on the svg
const ROOM_CSS = STATION_ROOMS.map(
  ({ id }) =>
    `.station[data-lit~="${id}"] [data-lamp="${id}"]{opacity:1}` +
    `.station[data-hot="${id}"] [data-lamp="${id}"]{opacity:1;filter:brightness(1.25)}` +
    `.station[data-hot="${id}"] [data-room-hit="${id}"]{stroke:var(--amber);fill:rgba(255,196,77,.1)}`,
).join("");

export function HomeStation({ lit, hot, onHot, links, label }: Props) {
  const router = useRouter();
  return (
    <svg className="station" viewBox={STATION_VIEWBOX} role="group" aria-label={label} data-lit={lit.join(" ")} data-hot={hot ?? undefined}>
      <style>{ROOM_CSS}</style>
      <g className="station__art" aria-hidden="true" dangerouslySetInnerHTML={{ __html: STATION_ART }} />
      <g className="station__hits">
        {STATION_ROOMS.map((room) => {
          const href = links[room.id];
          const open = () => {
            if (href) router.push(href);
            else onHot(room.id);
          };
          return (
            <path
              key={room.id}
              d={room.d}
              data-room-hit={room.id}
              role={href ? "link" : "button"}
              tabIndex={0}
              aria-label={href ? `${room.label}: abrir` : `${room.label}: mostrar na lista`}
              onMouseEnter={() => onHot(room.id)}
              onMouseLeave={() => onHot(null)}
              onFocus={() => onHot(room.id)}
              onBlur={() => onHot(null)}
              onClick={open}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  open();
                }
              }}
            />
          );
        })}
      </g>
    </svg>
  );
}
