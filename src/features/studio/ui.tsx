"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef, useState } from "react";
import { type Asset, assetUrl, saveFiles } from "./db";
import { ACCEPT, type AssetCategory } from "./model";

const LINKS = [
  ["/studio", "Painel"],
  ["/studio/personagens", "Personagens"],
  ["/studio/animacao", "Animação"],
  ["/studio/cutscenes", "Cutscenes"],
  ["/studio/arquivos", "Arquivos"],
  ["/studio/integracoes", "Integrações"],
] as const;

export function StudioNav() {
  const path = usePathname();
  return (
    <nav className="st-nav" aria-label="Estúdio">
      <Link href="/studio" className="st-brand">
        <span className="st-brand__mark" aria-hidden="true" />
        <div>
          <b>Estúdio 2.5D</b>
          <small>Estação Varanda</small>
        </div>
      </Link>
      {LINKS.map(([href, label]) => {
        const on = href === "/studio" ? path === href : path.startsWith(href);
        return (
          <Link key={href} href={href} className="st-nav__link" aria-current={on ? "page" : undefined}>
            <span className="st-nav__dot" aria-hidden="true" />
            {label}
          </Link>
        );
      })}
      <p className="st-nav__foot">
        <Link href="/">Voltar ao curso de inglês</Link>
      </p>
    </nav>
  );
}

export function Pill({ state, children }: { state: string; children: React.ReactNode }) {
  return <span className="st-pill" data-state={state}>{children}</span>;
}

/** Drag-and-drop or pick files; they are saved as new assets with the given metadata. */
export function Uploader({ meta, label = "Enviar arquivos", hint, accept = ACCEPT, onSaved }: { meta: Partial<Asset> & { category: AssetCategory }; label?: string; hint?: string; accept?: string; onSaved?: (a: Asset[]) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const [over, setOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ kind: "ok" | "error"; text: string } | null>(null);

  async function take(files: FileList | null) {
    if (!files?.length) return;
    setBusy(true);
    setMsg(null);
    try {
      const { saved, rejected } = await saveFiles(files, meta);
      if (saved.length) onSaved?.(saved);
      setMsg(rejected.length ? { kind: "error", text: `Enviados: ${saved.length}. Recusados: ${rejected.join("; ")}` } : { kind: "ok", text: `${saved.length} arquivo(s) guardado(s).` });
    } catch (e) {
      setMsg({ kind: "error", text: (e as Error).message });
    } finally {
      setBusy(false);
      if (input.current) input.current.value = "";
    }
  }

  return (
    <div
      className="st-drop"
      data-over={over ? "" : undefined}
      onDragOver={(e) => {
        e.preventDefault();
        setOver(true);
      }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setOver(false);
        void take(e.dataTransfer.files);
      }}
    >
      <p>{hint ?? "Arraste arquivos aqui ou escolha no computador."}</p>
      <label className="st-btn st-btn--primary">
        {busy ? "Guardando..." : label}
        <input ref={input} type="file" multiple accept={accept} disabled={busy} onChange={(e) => void take(e.target.files)} />
      </label>
      {msg && <p className={`st-msg st-msg--${msg.kind}`} role="status">{msg.text}</p>}
    </div>
  );
}

export function Thumb({ asset, className = "st-thumb" }: { asset: Asset; className?: string }) {
  if (asset.kind === "video") return <video className={className} src={assetUrl(asset)} muted playsInline preload="metadata" />;
  if (asset.kind === "spine") return <span className={className} style={{ display: "grid", placeItems: "center", fontSize: 11, color: "var(--muted)" }}>{asset.name.split(".").pop()}</span>;
  // eslint-disable-next-line @next/next/no-img-element -- local blob
  return <img className={className} src={assetUrl(asset)} alt="" />;
}

export function Empty({ children }: { children: React.ReactNode }) {
  return <div className="st-empty">{children}</div>;
}

export function Loading() {
  return <div className="st-skeleton" aria-label="Carregando" role="status" />;
}

export const bytes = (n: number) => (n > 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`);
export const when = (t: number) => new Date(t).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
