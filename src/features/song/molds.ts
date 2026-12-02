/** The molds the episodes teach, to spot inside a song the learner brings. */
const MOLDS: { en: string; pt: string; re: RegExp }[] = [
  { en: "want to", pt: "querer (I want to = eu quero)", re: /\bwants? to\b/i },
  { en: "wanna", pt: "quero (jeito falado de want to)", re: /\bwanna\b/i },
  { en: "need to", pt: "precisar (I need to = eu preciso)", re: /\bneeds? to\b/i },
  { en: "Can I", pt: "posso...?", re: /\bcan i\b/i },
  { en: "I'm going to / gonna", pt: "eu vou", re: /\b(i'?m going to|gonna)\b/i },
  { en: "because", pt: "porque", re: /\b(because|'?cause)\b/i },
  { en: "but", pt: "mas", re: /\bbut\b/i },
  { en: "I am / I'm", pt: "eu sou / estou", re: /\b(i am|i'm)\b/i },
  { en: "I have", pt: "eu tenho", re: /\bi have\b/i },
];

export function findMolds(text: string): { en: string; pt: string; line: string }[] {
  const lines = text.split("\n");
  return MOLDS.flatMap((m) => {
    const line = lines.find((l) => m.re.test(l.replace(/[’]/g, "'")));
    return line ? [{ en: m.en, pt: m.pt, line: line.trim() }] : [];
  });
}
