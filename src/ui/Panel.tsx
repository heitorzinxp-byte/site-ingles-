import type { ReactNode } from "react";

type Tone = "sun" | "sky" | "mint" | "coral" | "paper";

export function Panel({ tone, children, className = "" }: { tone: Tone; children: ReactNode; className?: string }) {
  return <div className={`panel panel--${tone} ${className}`.trim()}>{children}</div>;
}
