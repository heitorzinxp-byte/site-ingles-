"use client";
import { useEffect, useRef, useState } from "react";
import "@esotericsoftware/spine-player/dist/spine-player.css";
import { type Asset } from "./db";

const dataUri = (b: Blob) =>
  new Promise<string>((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(String(r.result));
    r.onerror = () => reject(r.error);
    r.readAsDataURL(b);
  });

/**
 * Plays a Spine 4.3 export (skeleton .json or .skel, .atlas and its page images) with the official web player.
 * The files come from the studio's storage and are handed to the player as data URIs, named as the atlas expects.
 */
export function SpinePreview({ files, animation, debug = false }: { files: Asset[]; animation?: string; debug?: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<{ kind: "idle" | "loading" | "ready" | "error"; text?: string; animations?: string[] }>({ kind: "idle" });
  const skeleton = files.find((f) => /\.(json|skel)$/i.test(f.name));
  const atlas = files.find((f) => /\.atlas$/i.test(f.name));
  const pages = files.filter((f) => f.kind === "image");

  useEffect(() => {
    if (!skeleton || !atlas || !host.current) return;
    let player: { dispose: () => void } | null = null;
    let gone = false;
    setState({ kind: "loading" });
    (async () => {
      try {
        const { SpinePlayer } = await import("@esotericsoftware/spine-player");
        const raw: Record<string, string> = {};
        raw[skeleton.name] = await dataUri(skeleton.blob);
        raw[atlas.name] = await dataUri(atlas.blob);
        for (const p of pages) raw[p.name] = await dataUri(p.blob);
        if (gone || !host.current) return;
        host.current.innerHTML = "";
        player = new SpinePlayer(host.current, {
          skeleton: skeleton.name,
          atlas: atlas.name,
          rawDataURIs: raw,
          animation,
          showControls: true,
          preserveDrawingBuffer: false,
          backgroundColor: "#0b0c0eff",
          debug: debug ? { bones: true, regions: false, meshes: false, bounds: false, paths: false, clipping: false, points: false, hulls: false } : false,
          success: (p) => setState({ kind: "ready", animations: p.skeleton?.data.animations.map((a) => a.name) ?? [] }),
          error: (_p, msg) => setState({ kind: "error", text: msg }),
        });
      } catch (e) {
        setState({ kind: "error", text: (e as Error).message });
      }
    })();
    return () => {
      gone = true;
      player?.dispose();
    };
  }, [skeleton, atlas, pages.map((p) => p.id).join(), animation, debug]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!skeleton || !atlas)
    return (
      <div className="st-empty">
        <p>Para ver o rig, envie a exportação do Spine 4.3: o esqueleto (.json ou .skel), o .atlas e as imagens do atlas.</p>
        <p className="st-faint">Faltando: {[!skeleton && "esqueleto", !atlas && ".atlas", !pages.length && "imagens"].filter(Boolean).join(", ")}</p>
      </div>
    );
  return (
    <div className="st-stage">
      <div ref={host} className="st-spine" />
      {state.kind === "loading" && <p className="st-msg st-msg--info" role="status">Carregando o rig...</p>}
      {state.kind === "error" && <p className="st-msg st-msg--error" role="alert">O player do Spine recusou os arquivos: {state.text}. Confira se a exportação é do Spine 4.3 e se os nomes das imagens batem com o .atlas.</p>}
      {state.kind === "ready" && state.animations && <p className="st-faint" style={{ padding: 8 }}>Animações no arquivo: {state.animations.join(", ") || "nenhuma"}</p>}
    </div>
  );
}
