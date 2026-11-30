export const TZ = "America/Sao_Paulo";

const dayFormat = new Intl.DateTimeFormat("en-CA", {
  timeZone: TZ,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

const partsFormat = new Intl.DateTimeFormat("en-US", {
  timeZone: TZ,
  hourCycle: "h23",
  year: "numeric",
  month: "numeric",
  day: "numeric",
  hour: "numeric",
  minute: "numeric",
  second: "numeric",
});

/** "YYYY-MM-DD" of the given instant in São Paulo. */
export function toStudyDay(instant: Date): string {
  return dayFormat.format(instant);
}

/** Calendar arithmetic on a "YYYY-MM-DD" string. */
export function addDays(day: string, n: number): string {
  const [y, m, d] = day.split("-").map(Number);
  const t = new Date(Date.UTC(y, m - 1, d + n));
  return t.toISOString().slice(0, 10);
}

/** Offset (ms) of São Paulo local time from UTC at the given instant. */
function offsetAt(ms: number): number {
  const p = Object.fromEntries(partsFormat.formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  const local = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second);
  return local - Math.floor(ms / 1000) * 1000;
}

/** First instant (ms) of the São Paulo day after the one containing `ms`. */
export function nextMidnight(ms: number): number {
  const [y, m, d] = toStudyDay(new Date(ms)).split("-").map(Number);
  const guess = Date.UTC(y, m - 1, d + 1) - offsetAt(ms);
  return guess - (offsetAt(guess) - offsetAt(ms));
}

/** Whole calendar days from `a` to `b` ("YYYY-MM-DD"); positive when b is later. */
export function daysBetween(a: string, b: string): number {
  const ms = (s: string) => {
    const [y, m, d] = s.split("-").map(Number);
    return Date.UTC(y, m - 1, d);
  };
  return Math.round((ms(b) - ms(a)) / 86_400_000);
}
