import type { BentoMood } from "@/domain/bentoMood";

export function bentoLine(mood: BentoMood, streak: number, offline: boolean): string {
  if (offline) return "Tô com a internet meio lenta aqui, mas pode estudar que eu anoto tudo depois.";
  switch (mood) {
    case "MISSED_YOU":
      return "Ô, que saudade! Bora retomar com calma?";
    case "PROUD":
      return "Isso aí! Já tá rendendo hoje.";
    case "CHEERING":
      return "Meta batida, rapaz! Que orgulho!";
    default:
      return streak > 0 ? `Bora, bicho! Dia ${streak} seguido.` : "Bora, bicho! Hoje é o primeiro dia.";
  }
}

export const COPY = {
  fixedTitle: "Pra começar",
  freeTitle: "Depois, você escolhe",
  soon: "em construção",
  seeAll: "ver todas as atividades",
  progress: (min: number) => `hoje: ${min} de 60 min`,
  fixedMinutes: "O Bento escolheu. Uns 25 minutos.",
  freeMinutes: "Três sugestões de hoje. Uns 35 minutos.",
};
