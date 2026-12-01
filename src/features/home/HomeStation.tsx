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

// a fixed scatter of stars over the roof line (deterministic, so server and client agree)
const STARS: [number, number, number][] = Array.from({ length: 46 }, (_, i) => {
  const a = Math.sin(i * 12.9898) * 43758.5453;
  const b = Math.sin(i * 78.233) * 12345.6789;
  return [Math.round((a - Math.floor(a)) * 1000), Math.round((b - Math.floor(b)) * 300), i % 5 === 0 ? 1.8 : 1.1];
});

// one rule per room, switched by the words in data-lit / data-hot on the svg
const ROOM_CSS = STATION_ROOMS.map(
  ({ id }, i) =>
    `.station[data-lit~="${id}"] [data-lamp="${id}"]{opacity:1;animation:lamp-on 900ms cubic-bezier(.16,1,.3,1) ${300 + i * 140}ms both}` +
    `.station[data-lit~="${id}"] [data-shade-room="${id}"]{opacity:0;transition-delay:${300 + i * 140}ms}` +
    `.station[data-hot="${id}"] [data-lamp="${id}"]{opacity:1;filter:brightness(1.25)}` +
    `.station[data-hot="${id}"] [data-room-hit="${id}"]{stroke:var(--amber);fill:rgba(255,196,77,.1)}` +
    `@media (hover:hover) and (pointer:fine){.station[data-hot="${id}"] .actor[data-room="${id}"]{translate:0 -6px}}`,
).join("");

export function HomeStation({ lit, hot, onHot, links, label }: Props) {
  const router = useRouter();
  return (
    <svg className="station" viewBox={STATION_VIEWBOX} role="group" aria-label={label} data-lit={lit.join(" ")} data-hot={hot ?? undefined}>
      <style>{ROOM_CSS}</style>
      <g className="station__sky" aria-hidden="true">
        {STARS.map(([x, y, r], i) => (
          <circle key={i} cx={x} cy={y} r={r} style={{ animationDelay: `${(i % 7) * -0.9}s` }} />
        ))}
      </g>
      <g className="station__art" aria-hidden="true" dangerouslySetInnerHTML={{ __html: STATION_ART }} />
      <g className="station__plaques" aria-hidden="true">
        {STATION_ROOMS.filter((r) => r.plaque && lit.includes(r.id)).map((r) => {
          const w = r.label.length * 8.6 + 22;
          return (
            <g key={r.id} className="plaque" data-plaque={r.id} transform={`translate(${r.anchor[0]} ${r.anchor[1]})`}>
              <rect x={-w / 2} y={-13} width={w} height={26} rx={13} />
              <text y={5} textAnchor="middle">{r.label}</text>
            </g>
          );
        })}
      </g>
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
