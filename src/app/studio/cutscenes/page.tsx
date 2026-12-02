import { Suspense } from "react";
import { episodeCatalog, projectCharacters, referenceSlots } from "@/features/studio/catalog";
import { CutsceneStudio } from "@/features/studio/Cutscenes";

export const dynamic = "force-dynamic";

export default function CutscenesPage() {
  return (
    <Suspense fallback={<div className="st-skeleton" />}>
      <CutsceneStudio episodes={episodeCatalog()} characters={projectCharacters()} slots={referenceSlots()} />
    </Suspense>
  );
}
