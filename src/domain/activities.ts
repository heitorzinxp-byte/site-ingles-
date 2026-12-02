import type { CharacterId } from "./cast";

export type Activity = { id: string; title: string; host: CharacterId; part: "fixed" | "free"; available: boolean; href?: string };

const a = (id: string, title: string, host: CharacterId, part: Activity["part"]): Activity => ({
  id,
  title,
  host,
  part,
  available: false,
});

export const ACTIVITIES: Activity[] = [
  a("review", "Revisão do dia", "kai", "fixed"),
  a("pattern-of-the-day", "Molde do dia", "bento", "fixed"),
  a("kennedy-questions", "Perguntas do Kennedy", "kennedy", "free"),
  a("brothers-story", "Qual irmão acertou?", "brothers", "free"),
  a("scene", "Cena difícil", "roxanne", "free"),
  a("inside-the-line", "Por dentro da fala", "dusty", "free"),
  a("shadowing", "Imite a fala", "vox", "free"),
  a("build-sentences", "Monte a frase", "maeve", "free"),
  a("reading", "Leitura", "juno", "free"),
  { ...a("song", "Refrão novo", "lola", "free"), available: true, href: "/atividade/refrao" },
  a("influencers", "Fala de influencer", "static", "free"),
  a("series", "Cena de série", "grimm", "free"),
  a("surprise", "Desafio surpresa", "ozzie", "free"),
  a("bring-your-own", "Traga seu conteúdo", "bento", "free"),
];
