"use client";
import { useMemo, useState } from "react";
import type { EpisodeEntry, ProjectCharacter } from "./catalog";
import { type Asset, assetUrl, del, download, put, useStore } from "./db";
import { type AssetCategory, type AssetKind, CATEGORIES } from "./model";
import { Empty, Loading, Thumb, Uploader, bytes, when } from "./ui";

const KINDS: Record<AssetKind, string> = { image: "Imagem", svg: "SVG", gif: "GIF", video: "Vídeo", spine: "Spine / dados", other: "Outro" };

export function AssetLibrary({ characters, episodes }: { characters: ProjectCharacter[]; episodes: EpisodeEntry[] }) {
  const { items, error, loading } = useStore("assets");
  const projects = useStore("projects");
  const custom = useStore("characters");
  const [f, setF] = useState({ q: "", category: "", kind: "", character: "", episode: "", project: "" });
  const [sel, setSel] = useState<string | null>(null);
  const [up, setUp] = useState<{ category: AssetCategory; character: string; episode: string }>({ category: "reference", character: "", episode: "" });

  const people = [...characters.map((c) => ({ id: c.id, name: c.name })), { id: "ref:masculino-00", name: "Masculino (00)" }, { id: "ref:feminina-rosa", name: "Feminina (rosa)" }, ...(custom.items ?? []).filter((c) => !c.builtIn).map((c) => ({ id: c.id, name: c.name }))];
  const nameOf = (id?: string) => people.find((p) => p.id === id)?.name ?? id;
  const shown = useMemo(
    () =>
      (items ?? []).filter(
        (a) =>
          (!f.q || a.name.toLowerCase().includes(f.q.toLowerCase())) &&
          (!f.category || a.category === f.category) &&
          (!f.kind || a.kind === f.kind) &&
          (!f.character || a.character === f.character) &&
          (!f.episode || String(a.episode) === f.episode) &&
          (!f.project || a.project === f.project),
      ),
    [items, f],
  );
  const current = (items ?? []).find((a) => a.id === sel) ?? null;
  const total = (items ?? []).reduce((n, a) => n + a.size, 0);

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker">Mídia</p>
          <h1>Arquivos</h1>
          <p>PNG, JPG, WebP, SVG, GIF, MP4, WebM, exportações do Spine e atlas. Organizados por projeto, episódio, personagem, cena e categoria. Guardados neste navegador ({bytes(total)}).</p>
        </div>
      </header>
      {error && <p className="st-msg st-msg--error">{error}</p>}

      <section className="st-panel" aria-label="Enviar">
        <div className="st-form">
          <label className="st-field">Categoria<select className="st-select" value={up.category} onChange={(e) => setUp({ ...up, category: e.target.value as AssetCategory })}>{Object.entries(CATEGORIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
          <label className="st-field">Personagem<select className="st-select" value={up.character} onChange={(e) => setUp({ ...up, character: e.target.value })}><option value="">Nenhum</option>{people.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
          <label className="st-field">Episódio<select className="st-select" value={up.episode} onChange={(e) => setUp({ ...up, episode: e.target.value })}><option value="">Nenhum</option>{episodes.map((e) => <option key={e.number} value={e.number}>{e.number}. {e.title}</option>)}</select></label>
        </div>
        <Uploader meta={{ category: up.category, character: up.character || undefined, episode: up.episode ? +up.episode : undefined }} />
      </section>

      <section className="st-panel" aria-label="Filtros">
        <div className="st-form">
          <label className="st-field">Buscar<input className="st-input" type="search" value={f.q} onChange={(e) => setF({ ...f, q: e.target.value })} /></label>
          <label className="st-field">Categoria<select className="st-select" value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })}><option value="">Todas</option>{Object.entries(CATEGORIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
          <label className="st-field">Tipo<select className="st-select" value={f.kind} onChange={(e) => setF({ ...f, kind: e.target.value })}><option value="">Todos</option>{Object.entries(KINDS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
          <label className="st-field">Personagem<select className="st-select" value={f.character} onChange={(e) => setF({ ...f, character: e.target.value })}><option value="">Todos</option>{people.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
          <label className="st-field">Episódio<select className="st-select" value={f.episode} onChange={(e) => setF({ ...f, episode: e.target.value })}><option value="">Todos</option>{episodes.map((e) => <option key={e.number} value={e.number}>{e.number}</option>)}</select></label>
          <label className="st-field">Projeto<select className="st-select" value={f.project} onChange={(e) => setF({ ...f, project: e.target.value })}><option value="">Todos</option>{(projects.items ?? []).map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
        </div>
      </section>

      <div className="st-split">
        <section className="st-panel">
          <div className="st-panel__head"><h2>{shown.length} arquivo(s)</h2></div>
          {loading ? <Loading /> : shown.length ? (
            <div className="st-media">
              {shown.map((a) => (
                <button key={a.id} type="button" className="st-media__item" aria-pressed={sel === a.id} onClick={() => setSel(a.id)}>
                  <span className="st-media__art"><Thumb asset={a} className="" /></span>
                  <span className="st-media__meta"><b>{a.name}</b><span className="st-tag">{CATEGORIES[a.category]} · {bytes(a.size)}</span></span>
                </button>
              ))}
            </div>
          ) : <Empty>{items?.length ? "Nenhum arquivo com esses filtros." : "Nenhum arquivo ainda. Envie acima."}</Empty>}
        </section>
        <aside className="st-panel" aria-label="Detalhes">
          {current ? <Details a={current} people={people} episodes={episodes} nameOf={nameOf} onDeleted={() => setSel(null)} /> : <p className="st-faint">Escolha um arquivo para ver a prévia e os dados.</p>}
        </aside>
      </div>
    </>
  );
}

function Details({ a, people, episodes, nameOf, onDeleted }: { a: Asset; people: { id: string; name: string }[]; episodes: EpisodeEntry[]; nameOf: (id?: string) => string | undefined; onDeleted: () => void }) {
  const save = (c: Partial<Asset>) => void put("assets", { ...a, ...c });
  return (
    <>
      <div className="st-compare" style={{ aspectRatio: "4/3" }}>
        {/* eslint-disable-next-line @next/next/no-img-element -- local blob */}
        {a.kind === "video" ? <video src={assetUrl(a)} controls playsInline style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} /> : a.kind === "spine" ? <span className="st-faint" style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center" }}>Arquivo de dados ({a.name.split(".").pop()})</span> : <img src={assetUrl(a)} alt={a.name} />}
      </div>
      <h2 style={{ wordBreak: "break-all" }}>{a.name}</h2>
      <dl className="st-faint" style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: "2px 10px", margin: 0 }}>
        <dt>Tipo</dt><dd style={{ margin: 0 }}>{a.mime}</dd>
        <dt>Tamanho</dt><dd style={{ margin: 0 }}>{bytes(a.size)}{a.width ? ` · ${a.width}×${a.height}px` : ""}</dd>
        <dt>Enviado</dt><dd style={{ margin: 0 }}>{when(a.createdAt)}</dd>
        {a.character && <><dt>Personagem</dt><dd style={{ margin: 0 }}>{nameOf(a.character)}</dd></>}
        {a.derivedFrom && <><dt>Origem</dt><dd style={{ margin: 0 }}>Variação feita no estúdio (a original não mudou)</dd></>}
        {a.note && <><dt>Nota</dt><dd style={{ margin: 0 }}>{a.note}</dd></>}
      </dl>
      <label className="st-field">Categoria<select className="st-select" value={a.category} onChange={(e) => save({ category: e.target.value as AssetCategory })}>{Object.entries(CATEGORIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
      <label className="st-field">Personagem<select className="st-select" value={a.character ?? ""} onChange={(e) => save({ character: e.target.value || undefined })}><option value="">Nenhum</option>{people.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
      <label className="st-field">Episódio<select className="st-select" value={a.episode ?? ""} onChange={(e) => save({ episode: e.target.value ? +e.target.value : undefined })}><option value="">Nenhum</option>{episodes.map((e) => <option key={e.number} value={e.number}>{e.number}. {e.title}</option>)}</select></label>
      <div className="st-transport">
        <button type="button" className="st-btn st-btn--sm" onClick={() => download(a.name, a.blob)}>Baixar</button>
        <button type="button" className="st-btn st-btn--sm st-btn--danger" onClick={async () => { if (confirm(`Apagar ${a.name}?`)) { await del("assets", a.id); onDeleted(); } }}>Apagar</button>
      </div>
    </>
  );
}
