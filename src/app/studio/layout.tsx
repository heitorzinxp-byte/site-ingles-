import type { Metadata } from "next";
import "@/features/studio/studio.css";
import { StudioNav } from "@/features/studio/ui";

export const metadata: Metadata = { title: "Estúdio 2.5D · Estação Varanda" };

export default function StudioLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="studio">
      <StudioNav />
      <main className="st-main">{children}</main>
    </div>
  );
}
