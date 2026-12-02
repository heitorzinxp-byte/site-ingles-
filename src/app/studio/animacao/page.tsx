import { Suspense } from "react";
import { projectCharacters } from "@/features/studio/catalog";
import { Workspace } from "@/features/studio/Workspace";

export const dynamic = "force-dynamic";

export default function AnimationPage() {
  return (
    <Suspense fallback={<div className="st-skeleton" />}>
      <Workspace characters={projectCharacters()} />
    </Suspense>
  );
}
