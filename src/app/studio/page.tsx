import { episodeCatalog, integrations, projectCharacters, referenceSlots } from "@/features/studio/catalog";
import { Dashboard } from "@/features/studio/Dashboard";

export const dynamic = "force-dynamic";

export default function StudioHome() {
  return <Dashboard characters={projectCharacters()} slots={referenceSlots()} episodes={episodeCatalog()} links={integrations()} />;
}
