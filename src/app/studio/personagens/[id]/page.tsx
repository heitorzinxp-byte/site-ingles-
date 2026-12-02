import { poseGroups, projectCharacters, referenceSlots } from "@/features/studio/catalog";
import { type CharacterBase, CharacterStudio } from "@/features/studio/CharacterStudio";

export const dynamic = "force-dynamic";

export default async function CharacterPage({ params }: { params: Promise<{ id: string }> }) {
  const id = decodeURIComponent((await params).id);
  const empty = { turnaround: [], expressions: [], poses: [] };
  let base: CharacterBase;
  const project = projectCharacters().find((c) => c.id === id);
  const slot = id.startsWith("ref:") ? referenceSlots().find((s) => `ref:${s.id}` === id) : undefined;
  if (project) {
    const g = poseGroups(project.poses);
    const art = project.main.split("/")[2];
    const url = (p: string) => `/characters/${art}/${p}.webp`;
    base = { id, name: project.name, source: "project", accent: "neutral", identity: "", main: project.main, groups: { turnaround: g.turnaround.map(url), expressions: g.expressions.map(url), poses: g.poses.map(url) } };
  } else if (slot) {
    base = { id, name: slot.name, source: "slot", accent: slot.accent, identity: slot.identity, main: slot.files[0] ?? null, groups: { ...empty, poses: slot.files.slice(1) } };
  } else {
    base = { id, name: "Personagem", source: "custom", accent: "neutral", identity: "", main: null, groups: empty };
  }
  return <CharacterStudio base={base} />;
}
