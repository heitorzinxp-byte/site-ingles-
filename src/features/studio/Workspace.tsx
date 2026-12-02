"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ProjectCharacter } from "./catalog";
import { type Asset, assetUrl, download, get, put, useStore } from "./db";
import { ANIM_TYPES, type AnimType, type Ease, type Key, type Layer, type Pose, type Project, frameCount, keyTimes, layerAt, newLayer, newProject, sample, setKey, snap, uid } from "./model";
import { SpinePreview } from "./SpinePreview";
import { Empty, Loading, Pill, Uploader, when } from "./ui";

const PROPS: (keyof Pose)[] = ["x", "y", "scale", "rot", "opacity"];
const LIMITS: Record<keyof Pose, [number, number, number]> = { x: [-800, 800, 1], y: [-500, 500, 1], scale: [0.2, 3, 0.01], rot: [-45, 45, 0.5], opacity: [0, 1, 0.01] };
const LABEL: Record<keyof Pose, string> = { x: "Posição X", y: "Posição Y", scale: "Escala", rot: "Rotação (°)", opacity: "Opacidade" };
const EASES: [Ease, string][] = [["linear", "Linear"], ["inOut", "Suave (entra e sai)"], ["in", "Acelera"], ["out", "Desacelera"], ["hold", "Segura (pose parada)"]];

export function Workspace({ characters }: { characters: ProjectCharacter[] }) {
  const params = useSearchParams();
  const router = useRouter();
  const projects = useStore("projects");
  const id = params.get("id");
  const [project, setProject] = useState<Project | null>(null);
  const [notFound, setNotFound] = useState(false);

  useEffect(() => {
    if (!id) return setProject(null);
    get("projects", id).then((p) => (p ? setProject(p) : setNotFound(true))).catch(() => setNotFound(true));
  }, [id]);

  // autosave half a second after the last change
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const update = useCallback((p: Project) => {
    const next = { ...p, updatedAt: Date.now() };
    setProject(next);
    if (saveTimer.current) clearTimeout(saveTimer.current);
    saveTimer.current = setTimeout(() => void put("projects", next), 500);
  }, []);

  if (id && notFound) return <Empty>Projeto não encontrado neste navegador. <Link className="st-btn" href="/studio/animacao">Ver projetos</Link></Empty>;
  if (id && !project) return <Loading />;
  if (!project)
    return (
      <>
        <header className="st-head">
          <div>
            <p className="st-kicker">Animação</p>
            <h1>Projetos de animação</h1>
            <p>Cada tipo usa a ferramenta certa. A e B rodam aqui no navegador; C toca exportações do Spine; D e E revisam vídeos feitos fora (Comfy Cloud, Blender).</p>
          </div>
        </header>
        <NewProject characters={characters} onCreate={async (p) => { await put("projects", p); router.push(`/studio/animacao?id=${p.id}`); }} />
        <section className="st-panel">
          <h2>Projetos</h2>
          {projects.error && <p className="st-msg st-msg--error">{projects.error}</p>}
          {projects.loading ? <Loading /> : projects.items?.length ? (
            <ul className="st-list">
              {projects.items.map((p) => (
                <li key={p.id} className="st-row">
                  <Pill state="optional">Tipo {p.type}</Pill>
                  <div className="st-row__main"><b>{p.name}</b><span className="st-faint">{ANIM_TYPES[p.type].name} · {p.layers.length} camadas · {when(p.updatedAt)}</span></div>
                  <Link className="st-btn st-btn--sm" href={`/studio/animacao?id=${p.id}`}>Abrir</Link>
                </li>
              ))}
            </ul>
          ) : <Empty>Nenhum projeto ainda. Crie o primeiro acima.</Empty>}
        </section>
      </>
    );
  return <Editor project={project} update={update} characters={characters} />;
}

function NewProject({ characters, onCreate }: { characters: ProjectCharacter[]; onCreate: (p: Project) => void }) {
  const [name, setName] = useState("");
  const [type, setType] = useState<AnimType>("A");
  const [who, setWho] = useState(characters[0]?.id ?? "");
  const [pose, setPose] = useState("");
  const c = characters.find((x) => x.id === who);
  function create(e: React.FormEvent) {
    e.preventDefault();
    const layers: Layer[] = [];
    if ((type === "A" || type === "B") && c) {
      const src = `/characters/${c.main.split("/")[2]}/${pose || c.main.split("/").pop()!.replace(".webp", "")}.webp`;
      const l = newLayer(c.name, src, type === "B" ? 0.7 : 0.6, true);
      l.keys = [{ t: 0, ...{ x: 0, y: 40, scale: 1, rot: 0, opacity: 1 }, ease: "inOut" }];
      layers.push(l);
    }
    const p = newProject(name.trim() || `${ANIM_TYPES[type].name} ${new Date().toLocaleDateString("pt-BR")}`, type, layers);
    if (type === "A") p.camera = [{ t: 0, x: 0, y: 0, scale: 1, rot: 0, opacity: 1, ease: "inOut" }, { t: 4, x: 0, y: -20, scale: 1.08, rot: 0, opacity: 1, ease: "linear" }];
    if (type === "B") p.camera = [{ t: 0, x: -120, y: 0, scale: 1, rot: 0, opacity: 1, ease: "inOut" }, { t: 4, x: 120, y: 0, scale: 1.05, rot: 0, opacity: 1, ease: "linear" }];
    if (type === "C") p.spine = { images: [] };
    onCreate(p);
  }
  return (
    <form className="st-panel" onSubmit={create} aria-label="Novo projeto">
      <h2>Novo projeto</h2>
      <div className="st-form">
        <label className="st-field">Nome<input className="st-input" value={name} onChange={(e) => setName(e.target.value)} placeholder="ex.: Kennedy chega na rodoviária" /></label>
        <label className="st-field">Tipo
          <select className="st-select" value={type} onChange={(e) => setType(e.target.value as AnimType)}>
            {(Object.keys(ANIM_TYPES) as AnimType[]).map((t) => <option key={t} value={t}>{t}. {ANIM_TYPES[t].name}</option>)}
          </select>
        </label>
        {(type === "A" || type === "B") && (
          <>
            <label className="st-field">Personagem
              <select className="st-select" value={who} onChange={(e) => { setWho(e.target.value); setPose(""); }}>{characters.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>
            </label>
            <label className="st-field">Pose
              <select className="st-select" value={pose} onChange={(e) => setPose(e.target.value)}>
                <option value="">Padrão</option>
                {c?.poses.map((p) => <option key={p}>{p}</option>)}
              </select>
            </label>
          </>
        )}
      </div>
      <p className="st-faint"><b>Ferramenta:</b> {ANIM_TYPES[type].tool}. <b>Precisa de:</b> {ANIM_TYPES[type].needs}</p>
      <div><button className="st-btn st-btn--primary" type="submit">Criar projeto</button></div>
    </form>
  );
}

// ------------------------------------------------------------------ editor

function useImages(project: Project, assets: Asset[]) {
  const [images, setImages] = useState<Record<string, HTMLImageElement>>({});
  const srcs = project.layers.map((l) => l.src).join("|");
  useEffect(() => {
    let live = true;
    for (const l of project.layers) {
      if (images[l.src]) continue;
      const a = l.src.startsWith("asset:") ? assets.find((x) => x.id === l.src.slice(6)) : null;
      const url = a ? assetUrl(a) : l.src.startsWith("asset:") ? null : l.src;
      if (!url) continue;
      const img = new Image();
      img.onload = () => live && setImages((m) => ({ ...m, [l.src]: img }));
      img.src = url;
    }
    return () => {
      live = false;
    };
  }, [srcs, assets.length]); // eslint-disable-line react-hooks/exhaustive-deps
  return images;
}

/** Draws the project at time t on a 2D canvas: layers back to front, parallax and idle motion from the model. */
function draw(g: CanvasRenderingContext2D, p: Project, t: number, images: Record<string, HTMLImageElement>, onion: boolean) {
  const W = p.width;
  const H = p.height;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = "#15171b";
  g.fillRect(0, 0, W, H);
  const layers = [...p.layers].sort((a, b) => a.depth - b.depth);
  const paint = (time: number, alpha: number) => {
    for (const l of layers) {
      const img = images[l.src];
      if (!img) continue;
      const s = layerAt(p, l, time);
      const cover = l.depth <= 0.15;
      const k = cover ? Math.max(W / img.naturalWidth, H / img.naturalHeight) * 1.15 : (H * 0.78) / img.naturalHeight;
      const w = img.naturalWidth * k * s.scale;
      const h = img.naturalHeight * k * s.scale * s.scaleY;
      g.save();
      g.globalAlpha = Math.max(0, Math.min(1, s.opacity)) * alpha;
      // characters stand on their feet: the pivot is the bottom centre
      const px = W / 2 + s.x;
      const py = cover ? H / 2 + s.y : H * 0.92 + s.y;
      g.translate(px, py);
      g.rotate((s.rot * Math.PI) / 180);
      g.drawImage(img, -w / 2, cover ? -h / 2 : -h, w, h);
      g.restore();
    }
  };
  if (onion) {
    const step = 4 / p.fps;
    paint(Math.max(0, t - step), 0.22);
    paint(Math.min(p.duration, t + step), 0.22);
  }
  paint(t, 1);
}

function Editor({ project: p, update, characters }: { project: Project; update: (p: Project) => void; characters: ProjectCharacter[] }) {
  const assets = useStore("assets");
  const list = assets.items ?? [];
  const images = useImages(p, list);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [t, setT] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [loop, setLoop] = useState(true);
  const [onion, setOnion] = useState(false);
  const [track, setTrack] = useState<string>(p.layers[0]?.id ?? "camera");
  const [selKey, setSelKey] = useState<number | null>(null);
  const [curveProp, setCurveProp] = useState<keyof Pose>("x");
  const [rec, setRec] = useState<{ busy: boolean; msg?: string; err?: string }>({ busy: false });
  const fc = frameCount(p);
  const visual = p.type === "A" || p.type === "B";

  useEffect(() => {
    const g = canvas.current?.getContext("2d");
    if (g) draw(g, p, t, images, onion && !playing);
  }, [p, t, images, onion, playing]);

  // playback clock
  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    let last = performance.now();
    const tick = (now: number) => {
      const dt = ((now - last) / 1000) * speed;
      last = now;
      setT((x) => {
        const n = x + dt;
        if (n < p.duration) return n;
        if (loop) return n % p.duration;
        setPlaying(false);
        return p.duration;
      });
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing, speed, loop, p.duration]);

  const keysOf = (id: string): Key[] => (id === "camera" ? p.camera : p.layers.find((l) => l.id === id)?.keys ?? []);
  const setKeysOf = (id: string, keys: Key[]) => update(id === "camera" ? { ...p, camera: keys } : { ...p, layers: p.layers.map((l) => (l.id === id ? { ...l, keys } : l)) });
  const keys = keysOf(track);
  const current = selKey !== null ? keys[selKey] : null;
  const pose = current ?? { ...sample(keys, t), t: snap(p, t), ease: "inOut" as Ease };
  const times = keyTimes(p);
  const stepFrame = (n: number) => { setPlaying(false); setT((x) => Math.min(p.duration, Math.max(0, snap(p, x + n / p.fps)))); };
  const jumpKey = (dir: 1 | -1) => {
    setPlaying(false);
    const target = dir > 0 ? times.find((k) => k > t + 1e-4) : [...times].reverse().find((k) => k < t - 1e-4);
    if (target !== undefined) setT(target);
  };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest("input, textarea, select")) return;
      if (e.key === " ") { e.preventDefault(); setPlaying((v) => !v); }
      if (e.key === "ArrowRight") stepFrame(1);
      if (e.key === "ArrowLeft") stepFrame(-1);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  function writeKey(change: Partial<Key>) {
    const k: Key = { ...pose, ...change, t: current ? current.t : snap(p, t) };
    const next = setKey(keys.filter((_, i) => i !== selKey), k, p.fps);
    setKeysOf(track, next);
    setSelKey(next.findIndex((x) => x.t === k.t));
  }

  async function exportVideo() {
    const c = canvas.current;
    if (!c || typeof MediaRecorder === "undefined") return setRec({ busy: false, err: "Este navegador não grava vídeo do canvas (MediaRecorder)." });
    const type = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"].find((m) => MediaRecorder.isTypeSupported(m));
    if (!type) return setRec({ busy: false, err: "Este navegador não exporta WebM." });
    setPlaying(false);
    setRec({ busy: true, msg: "Gravando em tempo real..." });
    const g = c.getContext("2d")!;
    const stream = c.captureStream(p.fps);
    const chunks: Blob[] = [];
    const r = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 6_000_000 });
    r.ondataavailable = (e) => e.data.size && chunks.push(e.data);
    const done = new Promise<void>((resolve) => (r.onstop = () => resolve()));
    r.start();
    const t0 = performance.now();
    await new Promise<void>((resolve) => {
      const frame = () => {
        const time = (performance.now() - t0) / 1000;
        draw(g, p, Math.min(time, p.duration), images, false);
        if (time < p.duration) requestAnimationFrame(frame);
        else resolve();
      };
      requestAnimationFrame(frame);
    });
    r.stop();
    await done;
    const blob = new Blob(chunks, { type: "video/webm" });
    const name = `${p.name.replace(/[^\w-]+/g, "-")}.webm`;
    await put("assets", { id: uid(), name, mime: "video/webm", kind: "video", category: "export", size: blob.size, project: p.id, createdAt: Date.now(), blob, note: `${p.duration}s a ${p.fps} fps` });
    download(name, blob);
    setRec({ busy: false, msg: `Vídeo exportado (${name}) e guardado em Arquivos.` });
    draw(g, p, t, images, onion);
  }

  async function exportFrame() {
    const c = canvas.current;
    if (!c) return;
    const blob = await new Promise<Blob | null>((res) => c.toBlob(res, "image/png"));
    if (!blob) return;
    const name = `${p.name.replace(/[^\w-]+/g, "-")}-quadro-${Math.round(t * p.fps)}.png`;
    await put("assets", { id: uid(), name, mime: "image/png", kind: "image", category: "export", size: blob.size, width: p.width, height: p.height, project: p.id, createdAt: Date.now(), blob });
    download(name, blob);
    setRec({ busy: false, msg: `Quadro ${Math.round(t * p.fps)} exportado.` });
  }

  const exportJson = () => download(`${p.name.replace(/[^\w-]+/g, "-")}.json`, new Blob([JSON.stringify(p, null, 2)], { type: "application/json" }));

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker"><Link href="/studio/animacao">Animação</Link> / tipo {p.type}</p>
          <input className="st-input" aria-label="Nome do projeto" value={p.name} onChange={(e) => update({ ...p, name: e.target.value })} style={{ font: "800 22px/1.2 var(--font-nunito)", background: "transparent", border: "1px solid transparent", padding: "2px 4px" }} />
          <p>{ANIM_TYPES[p.type].name}. Ferramenta: {ANIM_TYPES[p.type].tool}.</p>
        </div>
        <div className="st-transport">
          {visual && <button type="button" className="st-btn" disabled={rec.busy} onClick={exportVideo}>{rec.busy ? "Gravando..." : "Exportar WebM"}</button>}
          {visual && <button type="button" className="st-btn" onClick={exportFrame}>Exportar quadro PNG</button>}
          <button type="button" className="st-btn" onClick={exportJson}>Exportar JSON</button>
        </div>
      </header>
      {rec.msg && <p className="st-msg st-msg--ok" role="status">{rec.msg}</p>}
      {rec.err && <p className="st-msg st-msg--error">{rec.err}</p>}

      {p.type === "C" && <SpineProject p={p} assets={list} />}
      {(p.type === "D" || p.type === "E") && <VideoReview p={p} assets={list} update={update} />}

      {visual && (
        <div className="st-split">
          <section className="st-panel">
            <div className="st-stage">
              <canvas ref={canvas} width={p.width} height={p.height} aria-label={`Prévia de ${p.name}`} />
              {!p.layers.length && <p className="st-stage__badge st-msg st-msg--info">Adicione uma camada para começar.</p>}
            </div>
            <div className="st-transport">
              <button type="button" className="st-btn st-btn--sm" onClick={() => { setPlaying(false); setT(0); }} aria-label="Início">⏮</button>
              <button type="button" className="st-btn st-btn--sm" onClick={() => jumpKey(-1)} aria-label="Keyframe anterior">◆←</button>
              <button type="button" className="st-btn st-btn--sm" onClick={() => stepFrame(-1)} aria-label="Quadro anterior">−1</button>
              <button type="button" className="st-btn st-btn--primary st-btn--sm" onClick={() => setPlaying((v) => !v)}>{playing ? "Pausar" : "Tocar"}</button>
              <button type="button" className="st-btn st-btn--sm" onClick={() => stepFrame(1)} aria-label="Próximo quadro">+1</button>
              <button type="button" className="st-btn st-btn--sm" onClick={() => jumpKey(1)} aria-label="Próximo keyframe">→◆</button>
              <span className="st-time" aria-live="off">{t.toFixed(2)}s · quadro {Math.round(t * p.fps)}/{fc}</span>
              {[1, 0.5, 0.25].map((s) => <button key={s} type="button" className="st-btn st-btn--sm" aria-pressed={speed === s} onClick={() => setSpeed(s)}>{s}×</button>)}
              <button type="button" className="st-btn st-btn--sm" aria-pressed={loop} onClick={() => setLoop((v) => !v)}>Loop</button>
              <button type="button" className="st-btn st-btn--sm" aria-pressed={onion} onClick={() => setOnion((v) => !v)} title="Mostra as poses 4 quadros antes e depois">Comparar poses</button>
            </div>
            <Timeline p={p} t={t} setT={(x) => { setPlaying(false); setT(x); }} track={track} setTrack={(id) => { setTrack(id); setSelKey(null); }} selKey={selKey} setSelKey={(i, time) => { setSelKey(i); setPlaying(false); setT(time); }} />
            <div className="st-panel__head">
              <h3>Curva de movimento</h3>
              <select className="st-select" style={{ width: "auto" }} value={curveProp} onChange={(e) => setCurveProp(e.target.value as keyof Pose)} aria-label="Propriedade da curva">
                {PROPS.map((k) => <option key={k} value={k}>{LABEL[k]}</option>)}
              </select>
            </div>
            <Curve keys={keys} duration={p.duration} prop={curveProp} t={t} />
          </section>

          <aside className="st-panel" aria-label="Inspetor">
            <h2>{track === "camera" ? "Câmera" : p.layers.find((l) => l.id === track)?.label}</h2>
            <p className="st-faint">{current ? `Keyframe em ${current.t.toFixed(2)}s` : `Sem keyframe em ${snap(p, t).toFixed(2)}s: mexer aqui grava um.`}</p>
            {PROPS.map((k) => {
              const [min, max, step] = LIMITS[k];
              return (
                <label key={k} className="st-field">{LABEL[k]}: {Number(pose[k]).toFixed(k === "scale" || k === "opacity" ? 2 : 0)}
                  <input className="st-input" type="range" min={min} max={max} step={step} value={pose[k]} onChange={(e) => writeKey({ [k]: +e.target.value })} />
                </label>
              );
            })}
            <label className="st-field">Transição até o próximo keyframe
              <select className="st-select" value={pose.ease} onChange={(e) => writeKey({ ease: e.target.value as Ease })}>{EASES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
            </label>
            <div className="st-transport">
              <button type="button" className="st-btn st-btn--sm" onClick={() => writeKey({})}>Gravar keyframe aqui</button>
              <button type="button" className="st-btn st-btn--sm st-btn--danger" disabled={selKey === null} onClick={() => { setKeysOf(track, keys.filter((_, i) => i !== selKey)); setSelKey(null); }}>Apagar keyframe</button>
            </div>
            {track !== "camera" && <LayerSettings p={p} id={track} update={update} />}
            <div className="st-form">
              <label className="st-field">Duração (s)<input className="st-input" type="number" min={0.5} max={60} step={0.5} value={p.duration} onChange={(e) => update({ ...p, duration: Math.max(0.5, Math.min(60, +e.target.value || 1)) })} /></label>
              <label className="st-field">FPS
                <select className="st-select" value={p.fps} onChange={(e) => update({ ...p, fps: +e.target.value })}>{[12, 24, 30, 60].map((f) => <option key={f}>{f}</option>)}</select>
              </label>
            </div>
            <AddLayer p={p} update={update} characters={characters} assets={list} onAdded={setTrack} />
          </aside>
        </div>
      )}
    </>
  );
}

function Timeline({ p, t, setT, track, setTrack, selKey, setSelKey }: { p: Project; t: number; setT: (t: number) => void; track: string; setTrack: (id: string) => void; selKey: number | null; setSelKey: (i: number, t: number) => void }) {
  const rows = [{ id: "camera", label: "Câmera", keys: p.camera }, ...[...p.layers].sort((a, b) => b.depth - a.depth).map((l) => ({ id: l.id, label: l.label, keys: l.keys }))];
  const pct = (x: number) => `${(x / p.duration) * 100}%`;
  const ticks = Array.from({ length: Math.floor(p.duration) + 1 }, (_, i) => i);
  const seek = (e: React.MouseEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setT(snap(p, Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * p.duration));
  };
  return (
    <div className="st-timeline" aria-label="Timeline">
      <div className="st-track">
        <span className="st-faint">Tempo</span>
        <div className="st-ruler" onClick={seek}>
          {ticks.map((s) => <span key={s} style={{ left: pct(s) }}>{s}s</span>)}
          <div className="st-playhead" style={{ left: pct(t) }} />
        </div>
      </div>
      {rows.map((r) => (
        <div key={r.id} className="st-track">
          <button type="button" className="st-track__name" aria-pressed={track === r.id} onClick={() => setTrack(r.id)}>{r.label}</button>
          <div className="st-track__lane" onClick={(e) => { setTrack(r.id); seek(e); }} role="presentation">
            {r.keys.map((k, i) => (
              <button
                key={`${k.t}-${i}`}
                type="button"
                className="st-key"
                data-ease={k.ease}
                style={{ left: pct(k.t) }}
                aria-label={`Keyframe ${k.t.toFixed(2)}s`}
                aria-pressed={track === r.id && selKey === i}
                onClick={(e) => { e.stopPropagation(); setTrack(r.id); setSelKey(i, k.t); }}
              />
            ))}
            <div className="st-playhead" style={{ left: pct(t) }} />
          </div>
        </div>
      ))}
    </div>
  );
}

function Curve({ keys, duration, prop, t }: { keys: Key[]; duration: number; prop: keyof Pose; t: number }) {
  const [min, max] = LIMITS[prop];
  const pts = Array.from({ length: 121 }, (_, i) => {
    const time = (i / 120) * duration;
    const v = sample(keys, time)[prop];
    return `${(i / 120) * 400},${90 - ((v - min) / (max - min)) * 80 - 5}`;
  });
  return (
    <svg className="st-curve" viewBox="0 0 400 90" preserveAspectRatio="none" role="img" aria-label={`Curva de ${LABEL[prop]}`}>
      <line x1={(t / duration) * 400} x2={(t / duration) * 400} y1={0} y2={90} />
      <path d={`M${pts.join(" L")}`} />
    </svg>
  );
}

function LayerSettings({ p, id, update }: { p: Project; id: string; update: (p: Project) => void }) {
  const l = p.layers.find((x) => x.id === id);
  if (!l) return null;
  const set = (c: Partial<Layer>) => update({ ...p, layers: p.layers.map((x) => (x.id === id ? { ...x, ...c } : x)) });
  return (
    <div className="st-beat">
      <h3>Camada</h3>
      <label className="st-field">Profundidade (0 fundo, 1 frente): {l.depth.toFixed(2)}<input className="st-input" type="range" min={0} max={1} step={0.05} value={l.depth} onChange={(e) => set({ depth: +e.target.value })} /></label>
      <label className="st-field">Respiração: {(l.idle.breathe * 100).toFixed(1)}%<input className="st-input" type="range" min={0} max={0.04} step={0.002} value={l.idle.breathe} onChange={(e) => set({ idle: { ...l.idle, breathe: +e.target.value } })} /></label>
      <label className="st-field">Balanço: {l.idle.sway.toFixed(1)}°<input className="st-input" type="range" min={0} max={3} step={0.1} value={l.idle.sway} onChange={(e) => set({ idle: { ...l.idle, sway: +e.target.value } })} /></label>
      <button type="button" className="st-btn st-btn--sm st-btn--danger" onClick={() => update({ ...p, layers: p.layers.filter((x) => x.id !== id) })}>Remover camada</button>
    </div>
  );
}

function AddLayer({ p, update, characters, assets, onAdded }: { p: Project; update: (p: Project) => void; characters: ProjectCharacter[]; assets: Asset[]; onAdded: (id: string) => void }) {
  const images = assets.filter((a) => a.kind === "image" || a.kind === "svg");
  const options = [
    ...characters.flatMap((c) => c.poses.map((pose) => ({ v: `/characters/${c.main.split("/")[2]}/${pose}.webp`, label: `${c.name}: ${pose}`, character: true }))),
    ...images.map((a) => ({ v: `asset:${a.id}`, label: `Arquivo: ${a.name}`, character: a.category !== "background" })),
  ];
  const [v, setV] = useState("");
  const [depth, setDepth] = useState(0.5);
  function add() {
    const o = options.find((x) => x.v === v);
    if (!o) return;
    const l = newLayer(o.label.replace(/^Arquivo: /, ""), o.v, depth, o.character && depth > 0.15);
    update({ ...p, layers: [...p.layers, l] });
    onAdded(l.id);
  }
  return (
    <div className="st-beat">
      <h3>Adicionar camada</h3>
      <select className="st-select" value={v} onChange={(e) => setV(e.target.value)} aria-label="Imagem da camada">
        <option value="">Escolha uma imagem</option>
        {options.map((o) => <option key={o.v} value={o.v}>{o.label}</option>)}
      </select>
      <label className="st-field">Profundidade: {depth.toFixed(2)} {depth <= 0.15 ? "(fundo: cobre a tela)" : ""}<input className="st-input" type="range" min={0} max={1} step={0.05} value={depth} onChange={(e) => setDepth(+e.target.value)} /></label>
      <button type="button" className="st-btn st-btn--sm" disabled={!v} onClick={add}>Adicionar</button>
      <Uploader meta={{ category: "background", project: p.id }} label="Enviar fundo ou camada" accept=".png,.jpg,.jpeg,.webp,.svg" />
    </div>
  );
}

function SpineProject({ p, assets }: { p: Project; assets: Asset[] }) {
  const files = assets.filter((a) => a.project === p.id && a.category === "spine");
  return (
    <section className="st-panel">
      <div className="st-panel__head"><h2>Animação esquelética</h2><Pill state="partial">Player web do Spine 4.3</Pill></div>
      <p className="st-muted">O rig, os ossos, o IK e as animações são feitos no Spine Editor (com a skill spine-animation no Claude Code). Aqui você toca a exportação, troca de animação e confere os ossos.</p>
      <SpinePreview files={files} debug />
      <Uploader meta={{ category: "spine", project: p.id }} label="Enviar exportação do Spine" hint="Esqueleto .json ou .skel, .atlas e as imagens do atlas." accept=".json,.skel,.atlas,.png,.webp" />
    </section>
  );
}

function VideoReview({ p, assets, update }: { p: Project; assets: Asset[]; update: (p: Project) => void }) {
  const videos = assets.filter((a) => a.kind === "video");
  const v = videos.find((a) => a.id === p.video);
  const ref = useRef<HTMLVideoElement>(null);
  const [rate, setRate] = useState(1);
  const step = (n: number) => {
    const el = ref.current;
    if (!el) return;
    el.pause();
    el.currentTime = Math.max(0, el.currentTime + n / p.fps);
  };
  const isAI = p.type === "D";
  return (
    <section className="st-panel">
      <div className="st-panel__head">
        <h2>{isAI ? "Sequência gerada por IA" : "Cena cinematográfica (Blender)"}</h2>
        <Pill state="disconnected">{isAI ? "Comfy Cloud não conectado ao site" : "Blender não disponível aqui"}</Pill>
      </div>
      <p className="st-muted">
        {isAI
          ? "A geração acontece no Claude Code com o plugin Comfy Cloud, só com sua autorização (gasta créditos). Envie o vídeo gerado para revisar aqui."
          : "Renderize no Blender 5.2+ (com as skills do Blender no Claude Code) e envie o MP4 ou WebM para revisar aqui."}
      </p>
      <button type="button" className="st-btn" disabled title="Indisponível: nenhum provedor conectado ao site">Gerar no site (indisponível)</button>
      <label className="st-field">Vídeo deste projeto
        <select className="st-select" value={p.video ?? ""} onChange={(e) => update({ ...p, video: e.target.value || undefined })}>
          <option value="">Escolha um vídeo enviado</option>
          {videos.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
      </label>
      {v ? (
        <>
          <div className="st-stage"><video ref={ref} src={assetUrl(v)} controls playsInline onLoadedMetadata={(e) => (e.currentTarget.playbackRate = rate)} /></div>
          <div className="st-transport">
            <button type="button" className="st-btn st-btn--sm" onClick={() => step(-1)}>−1 quadro</button>
            <button type="button" className="st-btn st-btn--sm" onClick={() => step(1)}>+1 quadro</button>
            {[1, 0.5, 0.25].map((s) => <button key={s} type="button" className="st-btn st-btn--sm" aria-pressed={rate === s} onClick={() => { setRate(s); if (ref.current) ref.current.playbackRate = s; }}>{s}×</button>)}
          </div>
        </>
      ) : <Empty>Nenhum vídeo escolhido.</Empty>}
      <Uploader meta={{ category: isAI ? "motion" : "cutscene", project: p.id }} label="Enviar vídeo (MP4/WebM)" accept=".mp4,.webm" onSaved={(a) => update({ ...p, video: a[0]?.id })} />
    </section>
  );
}

export function useProjectsFor(cutscene: string) {
  const projects = useStore("projects");
  return useMemo(() => (projects.items ?? []).filter((p) => p.cutscene === cutscene), [projects.items, cutscene]);
}
