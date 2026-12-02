"use client";
/* eslint-disable @next/next/no-img-element -- static cut-outs in the no-WebGL fallback */
import { useEffect, useRef, useState } from "react";
import { SPEAKERS } from "@/content/speakers";
import type { PlaceId, Speaker } from "@/domain/episode/types";
import type { StageRenderer, StageView } from "./StageRenderer";

type Props = StageView & { label: string };

const FALLBACK_BG: Record<PlaceId, string> = {
  rodoviaria: "linear-gradient(#cfe0ea 0 62%, #d7dde3 62%)",
  balcao: "linear-gradient(#d9d4ea 0 62%, #d9d3c7 62%)",
  portao13: "linear-gradient(#cfe0ea 0 62%, #d4dbe2 62%)",
  varanda: "linear-gradient(#83573a 0 62%, #9a6a43 62%)",
  estudio: "linear-gradient(#3a3f78 0 62%, #b9814f 62%)",
  sala: "linear-gradient(#5a5470 0 62%, #8a7a66 62%)",
  cozinha: "linear-gradient(#e8dcc0 0 62%, #d9cfb8 62%)",
  biblioteca: "linear-gradient(#3b2a3a 0 62%, #7a5233 62%)",
};

function reducedMotion(): boolean {
  return typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches === true;
}

export function Stage({ label, ...view }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const stageRef = useRef<StageRenderer | null>(null);
  const viewRef = useRef(view);
  viewRef.current = view;
  const [mode, setMode] = useState<"loading" | "3d" | "flat">("loading");

  useEffect(() => {
    let cancelled = false;
    let observer: ResizeObserver | null = null;
    void import("./StageRenderer").then(({ StageRenderer, hasWebGL }) => {
      if (cancelled || !canvasRef.current) return;
      if (!hasWebGL()) return setMode("flat");
      try {
        const stage = new StageRenderer(canvasRef.current, reducedMotion());
        stageRef.current = stage;
        stage.show(viewRef.current);
        observer = new ResizeObserver(() => stage.resize());
        observer.observe(canvasRef.current);
        setMode("3d");
      } catch (err) {
        console.error("stage: WebGL failed, using the flat stage", err);
        setMode("flat");
      }
    });
    return () => {
      cancelled = true;
      observer?.disconnect();
      stageRef.current?.dispose();
      stageRef.current = null;
    };
  }, []);

  const key = `${view.place}|${view.cast.join()}|${view.speaker}|${JSON.stringify(view.poses)}`;
  useEffect(() => {
    stageRef.current?.show(viewRef.current);
  }, [key]);

  return (
    <div className={`stage stage--${mode}`} role="img" aria-label={label}>
      <canvas ref={canvasRef} className="stage__canvas" hidden={mode === "flat"} />
      {mode === "flat" && (
        <div className="stage__flat" style={{ background: FALLBACK_BG[view.place] }}>
          {view.cast.filter((w) => SPEAKERS[w].art).map((who: Speaker) => {
            const info = SPEAKERS[who];
            return (
              <img
                key={who}
                src={`/characters/${info.art}/${view.poses[who] ?? info.defaultPose}.webp`}
                alt=""
                className={who === view.speaker ? "is-speaking" : undefined}
                style={{ height: `${info.height * 40}%` }}
              />
            );
          })}
        </div>
      )}
    </div>
  );
}
