"use client";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { type Asset, type CharacterDoc, assetUrl, del, get, put, useStore } from "./db";
import { loadImage, palette, removeBackground } from "./imagetools";
import { type AssetCategory, CATEGORIES, uid } from "./model";
import { SpinePreview } from "./SpinePreview";
import { Empty, Loading, Pill, Thumb, Uploader, bytes, when } from "./ui";

/** What the server knows about the character: art already in the project, or the briefed reference slot. */
export type CharacterBase = {
  id: string;
  name: string;
  source: "project" | "slot" | "custom";
  accent: "cyan" | "red" | "neutral";
  identity: string;
  main: string | null;
  groups: { turnaround: string[]; expressions: string[]; poses: string[] };
};

const TABS = [
  ["ficha", "Ficha"],
  ["reference", "Referência original"],
  ["turnaround", "Turnaround"],
  ["expression", "Expressões"],
  ["pose", "Poses-chave"],
  ["anatomy", "Articulação"],
  ["bodypart", "Partes do corpo"],
  ["rig", "Rig"],
  ["compare", "Comparar identidade"],
  ["tools", "Remover fundo"],
] as const;
type Tab = (typeof TABS)[number][0];

const PARTS = ["cabeça", "cabelo (frente)", "cabelo (trás)", "olhos", "boca", "pescoço", "tronco", "quadril", "braço superior E", "antebraço E", "mão E", "braço superior D", "antebraço D", "mão D", "coxa E", "canela E", "pé E", "coxa D", "canela D", "pé D", "acessório", "roupa solta"];

type Pic = { key: string; src: string; label: string; asset?: Asset; project?: boolean };

export function CharacterStudio({ base }: { base: CharacterBase }) {
  const [tab, setTab] = useState<Tab>("ficha");
  const assets = useStore("assets");
  const cutscenes = useStore("cutscenes");
  const [doc, setDoc] = useState<CharacterDoc | null>(null);
  const [missing, setMissing] = useState(false);

  useEffect(() => {
    get("characters", base.id)
      .then((d) => {
        if (d) setDoc(d);
        else if (base.source === "custom") setMissing(true);
        else setDoc({ id: base.id, name: base.name, identity: base.identity, style: "", palette: [], clothing: "", accent: base.accent, builtIn: true, createdAt: Date.now() });
      })
      .catch(() => setMissing(true));
  }, [base]);

  const mine = useMemo(() => (assets.items ?? []).filter((a) => a.character === base.id), [assets.items, base.id]);
  const uploadedMain = mine.filter((a) => a.category === "reference" && a.kind === "image").at(-1);
  const main = base.main ?? (uploadedMain ? assetUrl(uploadedMain) : null);
  const pics = (cat: AssetCategory, project: string[] = []): Pic[] => [
    ...project.map((src) => ({ key: src, src, label: src.split("/").pop()!.replace(".webp", ""), project: true })),
    ...mine.filter((a) => a.category === cat && (a.kind === "image" || a.kind === "svg" || a.kind === "gif")).map((a) => ({ key: a.id, src: assetUrl(a), label: a.note || a.name, asset: a })),
  ];
  const allPics: Pic[] = [
    ...(main ? [{ key: "main", src: main, label: "Original" }] : []),
    ...pics("turnaround", base.groups.turnaround), ...pics("expression", base.groups.expressions), ...pics("pose", base.groups.poses),
    ...mine.filter((a) => a.kind === "image" && !["turnaround", "expression", "pose"].includes(a.category)).map((a) => ({ key: a.id, src: assetUrl(a), label: a.name, asset: a })),
  ];

  if (missing) return <Empty>Personagem não encontrado neste navegador. <Link className="st-btn" href="/studio/personagens">Voltar à biblioteca</Link></Empty>;
  const name = doc?.name ?? base.name;

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker"><Link href="/studio/personagens">Personagens</Link> / estúdio do personagem</p>
          <h1>{name}</h1>
          <p>{base.source === "project" ? "Arte do elenco dos episódios. As poses do projeto ficam como estão; tudo o que você enviar entra ao lado delas." : base.source === "slot" ? "Personagem de referência do estúdio. A identidade abaixo é o alvo; envie a imagem original para começar." : "Personagem criado no estúdio."}</p>
        </div>
        <Pill state={main ? "connected" : "disconnected"}>{main ? "Referência original presente" : "Falta a referência original"}</Pill>
      </header>

      <div className="st-tabs" role="tablist" aria-label="Seções do personagem">
        {TABS.map(([id, label]) => (
          <button key={id} type="button" role="tab" className="st-tab" aria-selected={tab === id} onClick={() => setTab(id)}>{label}</button>
        ))}
      </div>
      {assets.error && <p className="st-msg st-msg--error">{assets.error}</p>}
      {assets.loading ? <Loading /> : (
        <>
          {tab === "ficha" && doc && <Sheet base={base} doc={doc} main={main} onSave={setDoc} linked={(cutscenes.items ?? []).filter((c) => c.characters.includes(base.id))} />}
          {tab === "reference" && (
            <Gallery title="Referência original" note="A referência original define a identidade. Ela nunca é trocada por uma variação: envios novos entram como referências adicionais." pics={main ? [{ key: "main", src: main, label: "Original" }, ...pics("reference").filter((p) => p.src !== main)] : pics("reference")} upload={{ character: base.id, category: "reference" }} />
          )}
          {tab === "turnaround" && <Gallery title="Turnaround" note="Frente, três-quartos, lado e costas." pics={pics("turnaround", base.groups.turnaround)} upload={{ character: base.id, category: "turnaround" }} />}
          {tab === "expression" && <Gallery title="Folha de expressões" pics={pics("expression", base.groups.expressions)} upload={{ character: base.id, category: "expression" }} />}
          {tab === "pose" && <Gallery title="Poses-chave" pics={pics("pose", base.groups.poses)} upload={{ character: base.id, category: "pose" }} />}
          {tab === "anatomy" && <Gallery title="Referências de articulação" note="Onde dobram ombros, cotovelos, punhos, quadril, joelhos e tornozelos neste estilo. Use para posicionar os ossos do rig." pics={pics("anatomy")} upload={{ character: base.id, category: "anatomy" }} />}
          {tab === "bodypart" && <BodyParts id={base.id} parts={mine.filter((a) => a.category === "bodypart")} />}
          {tab === "rig" && (
            <section className="st-panel">
              <h2>Prévia do rig (Spine)</h2>
              <SpinePreview files={mine.filter((a) => a.category === "spine")} debug />
              <Uploader meta={{ character: base.id, category: "spine" }} label="Enviar exportação do Spine" hint="Esqueleto .json ou .skel, o .atlas e as imagens do atlas, juntos." accept=".json,.skel,.atlas,.png,.webp" />
            </section>
          )}
          {tab === "compare" && <Compare pics={allPics} main={main} />}
          {tab === "tools" && <BackgroundTool id={base.id} pics={allPics} />}
        </>
      )}
    </>
  );
}

function Sheet({ base, doc, main, linked, onSave }: { base: CharacterBase; doc: CharacterDoc; main: string | null; linked: { id: string; title: string; step: number }[]; onSave: (d: CharacterDoc) => void }) {
  const [d, setD] = useState(doc);
  const [msg, setMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  async function save() {
    await put("characters", d);
    onSave(d);
    setMsg("Ficha salva.");
  }
  async function extract() {
    if (!main) return;
    setBusy(true);
    try {
      setD({ ...d, palette: await palette(main) });
    } catch (e) {
      setMsg((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="st-split">
      <section className="st-panel">
        <h2>Identidade</h2>
        <label className="st-field">O que nunca muda (cabelo, rosto, roupa, acessórios)<textarea className="st-textarea" value={d.identity} onChange={(e) => setD({ ...d, identity: e.target.value })} /></label>
        <div className="st-form">
          <label className="st-field">Estilo visual<input className="st-input" value={d.style} onChange={(e) => setD({ ...d, style: e.target.value })} /></label>
          <label className="st-field">Destaque
            <select className="st-select" value={d.accent} onChange={(e) => setD({ ...d, accent: e.target.value as CharacterDoc["accent"] })}>
              <option value="neutral">Neutro</option><option value="cyan">Ciano</option><option value="red">Vermelho</option>
            </select>
          </label>
        </div>
        <label className="st-field">Roupas<textarea className="st-textarea" value={d.clothing} onChange={(e) => setD({ ...d, clothing: e.target.value })} /></label>
        <div className="st-panel__head">
          <h3>Paleta</h3>
          <button type="button" className="st-btn st-btn--sm" disabled={!main || busy} onClick={extract}>{busy ? "Lendo cores..." : "Extrair da referência"}</button>
        </div>
        {d.palette.length ? <div className="st-swatches">{d.palette.map((c) => <span key={c} className="st-swatch" style={{ background: c }} title={c} />)}</div> : <p className="st-faint">Sem paleta ainda.</p>}
        <div className="st-transport">
          <button type="button" className="st-btn st-btn--primary" onClick={save}>Salvar ficha</button>
          {msg && <span className="st-faint" role="status">{msg}</span>}
        </div>
      </section>
      <section className="st-panel">
        <div className="st-compare" style={{ aspectRatio: "3/4" }}>
          {/* eslint-disable-next-line @next/next/no-img-element -- reference */}
          {main ? <img src={main} alt={`Referência original de ${base.name}`} /> : <Empty>Sem referência original. Envie na aba “Referência original”.</Empty>}
        </div>
        <h3>Projetos vinculados</h3>
        {linked.length ? (
          <ul className="st-list">{linked.map((c) => <li key={c.id} className="st-row"><div className="st-row__main"><b>{c.title}</b></div><Pill state="doing">{c.step}/10</Pill><Link className="st-btn st-btn--sm" href={`/studio/cutscenes?id=${c.id}`}>Abrir</Link></li>)}</ul>
        ) : <p className="st-faint">Nenhuma cutscene usa este personagem ainda.</p>}
      </section>
    </div>
  );
}

function Gallery({ title, note, pics, upload }: { title: string; note?: string; pics: Pic[]; upload: Partial<Asset> & { category: AssetCategory } }) {
  return (
    <section className="st-panel">
      <div className="st-panel__head"><h2>{title}</h2><span className="st-faint">{pics.length} imagens</span></div>
      {note && <p className="st-muted">{note}</p>}
      {pics.length ? (
        <div className="st-media">
          {pics.map((p) => (
            <figure key={p.key} className="st-media__item" style={{ margin: 0, cursor: "default" }}>
              {/* eslint-disable-next-line @next/next/no-img-element -- reference art */}
              <span className="st-media__art"><img src={p.src} alt={p.label} loading="lazy" /></span>
              <figcaption className="st-media__meta">
                <b>{p.label}</b>
                <span className="st-tag">{p.project ? "Arte do projeto" : p.asset?.derivedFrom ? "Variação (derivada)" : "Enviada"}</span>
                {p.asset && <button type="button" className="st-btn st-btn--sm st-btn--ghost" onClick={() => confirm(`Apagar ${p.asset!.name} do estúdio?`) && del("assets", p.asset!.id)}>Apagar</button>}
              </figcaption>
            </figure>
          ))}
        </div>
      ) : <Empty>Nenhuma imagem nesta seção ainda.</Empty>}
      <Uploader meta={upload} accept=".png,.jpg,.jpeg,.webp,.svg,.gif" />
    </section>
  );
}

function BodyParts({ id, parts }: { id: string; parts: Asset[] }) {
  const [part, setPart] = useState(PARTS[0]);
  const byPart = PARTS.map((p) => [p, parts.filter((a) => a.note === p)] as const);
  return (
    <section className="st-panel">
      <h2>Partes do corpo separadas</h2>
      <p className="st-muted">PNGs com fundo transparente, uma parte por arquivo, cortados na articulação com sobra por baixo da parte vizinha. É deles que o rig do Spine é montado.</p>
      <div className="st-form">
        <label className="st-field">Parte que você vai enviar
          <select className="st-select" value={part} onChange={(e) => setPart(e.target.value)}>{PARTS.map((p) => <option key={p}>{p}</option>)}</select>
        </label>
      </div>
      <Uploader meta={{ character: id, category: "bodypart", note: part }} label={`Enviar: ${part}`} accept=".png,.webp" />
      <ul className="st-list">
        {byPart.map(([p, list]) => (
          <li key={p} className="st-row">
            {list[0] ? <Thumb asset={list[0]} /> : <span className="st-thumb" aria-hidden="true" />}
            <div className="st-row__main"><b>{p}</b><span className="st-faint">{list.length ? `${list.length} arquivo(s)` : "faltando"}</span></div>
            <Pill state={list.length ? "done" : "todo"}>{list.length ? "ok" : "falta"}</Pill>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Compare({ pics, main }: { pics: Pic[]; main: string | null }) {
  const [a, setA] = useState(main ?? pics[0]?.src ?? "");
  const [b, setB] = useState(pics.find((p) => p.asset?.derivedFrom || (p.asset && p.src !== main))?.src ?? pics[1]?.src ?? "");
  const [mode, setMode] = useState<"side" | "overlay" | "diff">("side");
  const [mix, setMix] = useState(50);
  if (pics.length < 2) return <Empty>Para comparar, é preciso ter pelo menos duas imagens do personagem: a original e uma variação.</Empty>;
  const pick = (v: string, set: (s: string) => void, label: string) => (
    <label className="st-field">{label}
      <select className="st-select" value={v} onChange={(e) => set(e.target.value)}>{pics.map((p) => <option key={p.key} value={p.src}>{p.label}</option>)}</select>
    </label>
  );
  return (
    <section className="st-panel">
      <h2>Comparação de identidade</h2>
      <p className="st-muted">Confira cabelo, rosto, roupa, cores e acessórios da variação contra a original. Na sobreposição e na diferença, o que mudou salta aos olhos.</p>
      <div className="st-form">
        {pick(a, setA, "Original")}
        {pick(b, setB, "Variação")}
        <label className="st-field">Modo
          <select className="st-select" value={mode} onChange={(e) => setMode(e.target.value as typeof mode)}>
            <option value="side">Lado a lado</option><option value="overlay">Sobreposição</option><option value="diff">Diferença</option>
          </select>
        </label>
        {mode === "overlay" && <label className="st-field">Mistura {mix}%<input className="st-input" type="range" min={0} max={100} value={mix} onChange={(e) => setMix(+e.target.value)} /></label>}
      </div>
      {mode === "side" ? (
        <div className="st-grid">
          {/* eslint-disable-next-line @next/next/no-img-element -- comparison */}
          <div className="st-compare"><img src={a} alt="Original" /></div>
          {/* eslint-disable-next-line @next/next/no-img-element -- comparison */}
          <div className="st-compare"><img src={b} alt="Variação" /></div>
        </div>
      ) : (
        <div className="st-compare" style={{ maxWidth: 520 }}>
          {/* eslint-disable-next-line @next/next/no-img-element -- comparison */}
          <img src={a} alt="Original" />
          {/* eslint-disable-next-line @next/next/no-img-element -- comparison */}
          <img src={b} alt="Variação" style={mode === "overlay" ? { opacity: mix / 100 } : { mixBlendMode: "difference" }} />
        </div>
      )}
    </section>
  );
}

function BackgroundTool({ id, pics }: { id: string; pics: Pic[] }) {
  const [src, setSrc] = useState(pics[0]?.src ?? "");
  const [tol, setTol] = useState(38);
  const [out, setOut] = useState<{ blob: Blob; url: string } | null>(null);
  const [state, setState] = useState<{ busy?: boolean; err?: string; ok?: string }>({});
  const source = pics.find((p) => p.src === src);

  async function run() {
    setState({ busy: true });
    try {
      const blob = await removeBackground(src, tol);
      if (out) URL.revokeObjectURL(out.url);
      setOut({ blob, url: URL.createObjectURL(blob) });
      setState({});
    } catch (e) {
      setState({ err: (e as Error).message });
    }
  }
  async function save() {
    if (!out) return;
    const img = await loadImage(out.url);
    const name = `${(source?.label ?? "imagem").replace(/\.[a-z]+$/i, "")}-sem-fundo.png`;
    await put("assets", { id: uid(), name, mime: "image/png", kind: "image", category: source?.asset?.category ?? "pose", size: out.blob.size, width: img.naturalWidth, height: img.naturalHeight, character: id, derivedFrom: source?.asset?.id ?? source?.src, note: "Fundo removido no estúdio", createdAt: Date.now(), blob: out.blob });
    setState({ ok: `Guardado como ${name}. A imagem original continua igual.` });
  }

  if (!pics.length) return <Empty>Envie uma imagem do personagem para remover o fundo.</Empty>;
  return (
    <section className="st-panel">
      <h2>Remover fundo e preparar PNG transparente</h2>
      <p className="st-muted">Funciona em folhas com fundo liso (branco ou uma cor só): apaga a cor da borda até encontrar o desenho. O resultado é salvo como uma nova variação; a original não muda.</p>
      <div className="st-form">
        <label className="st-field">Imagem
          <select className="st-select" value={src} onChange={(e) => { setSrc(e.target.value); setOut(null); }}>{pics.map((p) => <option key={p.key} value={p.src}>{p.label}</option>)}</select>
        </label>
        <label className="st-field">Tolerância {tol}<input className="st-input" type="range" min={5} max={120} value={tol} onChange={(e) => setTol(+e.target.value)} /></label>
      </div>
      <div className="st-transport">
        <button type="button" className="st-btn st-btn--primary" disabled={state.busy} onClick={run}>{state.busy ? "Processando..." : "Remover fundo"}</button>
        <button type="button" className="st-btn" disabled={!out} onClick={save}>Salvar como variação</button>
      </div>
      {state.err && <p className="st-msg st-msg--error">{state.err}</p>}
      {state.ok && <p className="st-msg st-msg--ok" role="status">{state.ok}</p>}
      <div className="st-grid">
        {/* eslint-disable-next-line @next/next/no-img-element -- before */}
        <div className="st-compare"><img src={src} alt="Antes" /></div>
        {/* eslint-disable-next-line @next/next/no-img-element -- after */}
        <div className="st-compare">{out ? <img src={out.url} alt="Depois" /> : <span className="st-faint" style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center" }}>O resultado aparece aqui</span>}</div>
      </div>
      {out && <p className="st-faint">PNG gerado: {bytes(out.blob.size)} · {when(Date.now())} · {CATEGORIES[source?.asset?.category ?? "pose"]}</p>}
    </section>
  );
}
