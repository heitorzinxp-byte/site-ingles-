import { AssetLibrary } from "@/features/studio/Assets";
import { episodeCatalog, projectCharacters } from "@/features/studio/catalog";

export const dynamic = "force-dynamic";

export default function AssetsPage() {
  return <AssetLibrary characters={projectCharacters()} episodes={episodeCatalog()} />;
}
