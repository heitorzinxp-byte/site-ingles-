import { projectCharacters, referenceSlots } from "@/features/studio/catalog";
import { CharacterLibrary } from "@/features/studio/Characters";

export const dynamic = "force-dynamic";

export default function CharactersPage() {
  return <CharacterLibrary characters={projectCharacters()} slots={referenceSlots()} />;
}
