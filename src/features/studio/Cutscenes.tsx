"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import type { EpisodeEntry, ProjectCharacter, ReferenceSlot } from "./catalog";
import { type Asset, assetUrl, download, get, put, useStore } from "./db";
import { ANIM_TYPES, type AnimType, type Beat, type Cutscene, PRINCIPLES, type Principle, STEPS, classify, newCutscene, newLayer, newProject, suggestBeats, uid } from "./model";
import { Empty, Loading, Pill, Uploader, when } from "./ui";

type Cast = { id: string; name: string; poses: { label: string; src: string }[]; accent?: "cyan" | "red" };

const SHOTS = ["plano geral", "plano médio", "plano americano", "close", "close extremo", "plongée (de cima)", "contra-plongée (de baixo)"];
const MOVES = ["parada", "zoom lento", "travelling lateral", "push-in dramático", "câmera na mão leve", "orbital (Blender)", "tremor de impacto"];

export function CutsceneStudio({ episodes, characters, slots }: { episodes: EpisodeEntry[]; characters: ProjectCharacter[]; slots: ReferenceSlot[] }) {
  const params = useSearchParams();
  const router = useRouter();
  const list = useStore("cutscenes");
  const id = params.get("id");
  const [cs, setCs] = useState<Cutscene | null>(null);
  const [missing, setMissing] = useState(false);
  const cast: Cast[] = [
    ...slots.map((s) => ({ id: `ref:${s.id}`, name: s.name, accent: s.accent, poses: s.files.map((f) => ({ label: f.split("/").pop()!, src: f })) })),
    ...characters.map((c) => ({ id: c.id, name: c.name, poses: c.poses.map((p) => ({ label: p, src: `/characters/${c.main.split("/")[2]}/${p}.webp` })) })),
  ];

  useEffect(() => {
    if (!id) return setCs(null);
    get("cutscenes", id).then((c) => (c ? setCs(c) : setMissing(true))).catch(() => setMissing(true));
  }, [id]);

  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const update = useCallback((c: Cutscene) => {
    const next = { ...c, updatedAt: Date.now() };
    setCs(next);
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => void put("cutscenes", next), 400);
  }, []);

  if (id && missing) return <Empty>Cutscene não encontrada neste navegador. <Link className="st-btn" href="/studio/cutscenes">Ver cutscenes</Link></Empty>;
  if (id && !cs) return <Loading />;
  if (!cs) {
    const all = list.items ?? [];
    return (
      <>
        <header className="st-head">
          <div>
            <p className="st-kicker">Produção especial</p>
            <h1>Cutscenes</h1>
            <p>Só os momentos importantes de um episódio viram animação completa: entradas, reações fortes, abraços, saltos, revelações, comemorações. O resto fica ilustrado.</p>
          </div>
          <button type="button" className="st-btn st-btn--primary" onClick={async () => {
            const e = episodes[0];
            const c = newCutscene(e.number, e.scenes[0].id, "Nova cutscene");
            await put("cutscenes", c);
            router.push(`/studio/cutscenes?id=${c.id}`);
          }}>Nova cutscene</button>
        </header>
        {list.error && <p className="st-msg st-msg--error">{list.error}</p>}
        {list.loading ? <Loading /> : all.length ? (
          <ul className="st-list">
            {all.map((c) => (
              <li key={c.id} className="st-row">
                <span className="st-pill" data-kind={c.kind}>{c.kind === "full" ? "Animação completa" : "Ilustrada"}</span>
                <div className="st-row__main"><b>{c.title}</b><span className="st-faint">Episódio {c.episode} · {c.approvedAt ? `aprovada ${when(c.approvedAt)}` : `passo ${c.step}/10: ${STEPS[c.step - 1]}`}</span></div>
                <div className="st-progress" style={{ width: 90 }}><span style={{ width: `${(c.approvedAt ? 10 : c.step) * 10}%` }} /></div>
                <Link className="st-btn st-btn--sm" href={`/studio/cutscenes?id=${c.id}`}>Abrir</Link>
              </li>
            ))}
          </ul>
        ) : <Empty>Nenhuma cutscene ainda. Comece por um momento marcante, como a chegada do Kennedy ou o abraço no fim de um episódio.</Empty>}
      </>
    );
  }
  return <Editor cs={cs} update={update} episodes={episodes} cast={cast} />;
}

function Editor({ cs, update, episodes, cast }: { cs: Cutscene; update: (c: Cutscene) => void; episodes: EpisodeEntry[]; cast: Cast[] }) {
  const router = useRouter();
  const [view, setView] = useState(cs.step);
  const assets = useStore("assets");
  const projects = useStore("projects");
  const ep = episodes.find((e) => e.number === cs.episode) ?? episodes[0];
  const scene = ep.scenes.find((s) => s.id === cs.sceneId) ?? ep.scenes[0];
  const mine = (assets.items ?? []).filter((a) => a.scene === cs.id);
  const linked = (projects.items ?? []).find((p) => p.id === cs.project);
  const advance = () => {
    const nextStep = Math.min(10, Math.max(cs.step, view + 1));
    update({ ...cs, step: nextStep });
    setView(Math.min(10, view + 1));
  };
  const verdict = classify(cs.description);

  async function makeProject(type: AnimType) {
    const p = newProject(`${cs.title} (cutscene)`, type);
    p.cutscene = cs.id;
    p.duration = Math.max(1, cs.duration);
    if (type === "A" || type === "B") {
      for (const who of cs.characters) {
        const c = cast.find((x) => x.id === who);
        const pose = c?.poses[0];
        if (pose) p.layers.push(newLayer(c!.name, pose.src, 0.6, true));
      }
    }
    if (type === "C") p.spine = { images: [] };
    await put("projects", p);
    update({ ...cs, project: p.id });
  }

  async function exportPackage() {
    const pack = {
      kind: "estacao-varanda/cutscene",
      version: 1,
      cutscene: cs,
      episode: { number: ep.number, title: ep.title, scene: scene.title },
      project: linked ? { id: linked.id, type: linked.type, name: linked.name } : null,
      assets: mine.map((a) => Object.fromEntries(Object.entries(a).filter(([k]) => k !== "blob"))),
      exportedAt: new Date().toISOString(),
    };
    const blob = new Blob([JSON.stringify(pack, null, 2)], { type: "application/json" });
    const name = `cutscene-${cs.title.replace(/[^\w-]+/g, "-")}.json`;
    await put("assets", { id: uid(), name, mime: "application/json", kind: "spine", category: "export", size: blob.size, scene: cs.id, episode: cs.episode, createdAt: Date.now(), blob, note: "Pacote da cutscene" });
    download(name, blob);
  }

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker"><Link href="/studio/cutscenes">Cutscenes</Link> / episódio {cs.episode}</p>
          <input className="st-input" aria-label="Título da cutscene" value={cs.title} onChange={(e) => update({ ...cs, title: e.target.value })} style={{ font: "800 22px/1.2 var(--font-nunito)", background: "transparent", border: "1px solid transparent", padding: "2px 4px" }} />
          <p>{ep.title} · {scene.title}</p>
        </div>
        <span className="st-pill" data-kind={cs.kind}>{cs.kind === "full" ? "Precisa de animação completa" : "Cena ilustrada (movimento sutil)"}</span>
      </header>

      <div className="st-split" style={{ gridTemplateColumns: "minmax(0, 260px) minmax(0, 1fr)" }}>
        <nav className="st-panel" aria-label="Passos">
          <div className="st-progress"><span style={{ width: `${(cs.approvedAt ? 10 : cs.step - 1) * 10}%` }} /></div>
          <ol className="st-steps">
            {STEPS.map((s, i) => (
              <li key={s} className="st-step" data-state={i + 1 < cs.step || cs.approvedAt ? (view === i + 1 ? "current" : "done") : view === i + 1 ? "current" : "todo"}>
                <button type="button" disabled={i + 1 > cs.step} onClick={() => setView(i + 1)}>{s}</button>
              </li>
            ))}
          </ol>
        </nav>

        <section className="st-panel">
          <h2>{view}. {STEPS[view - 1]}</h2>

          {view === 1 && (
            <label className="st-field">Episódio
              <select className="st-select" value={cs.episode} onChange={(e) => { const n = +e.target.value; const first = episodes.find((x) => x.number === n)!.scenes[0].id; update({ ...cs, episode: n, sceneId: first }); }}>
                {episodes.map((e) => <option key={e.number} value={e.number}>{e.number}. {e.title}</option>)}
              </select>
            </label>
          )}

          {view === 2 && (
            <>
              <label className="st-field">Cena
                <select className="st-select" value={scene.id} onChange={(e) => update({ ...cs, sceneId: e.target.value })}>
                  {ep.scenes.map((s) => <option key={s.id} value={s.id}>{s.title}</option>)}
                </select>
              </label>
              <p className="st-muted">{scene.context}</p>
              <p className="st-faint">Lugar: {scene.place} · Elenco: {scene.cast.join(", ")}</p>
            </>
          )}

          {view === 3 && (
            <div className="st-chips" role="group" aria-label="Personagens">
              {cast.map((c) => {
                const on = cs.characters.includes(c.id);
                return (
                  <button key={c.id} type="button" className="st-chip" aria-pressed={on} onClick={() => update({ ...cs, characters: on ? cs.characters.filter((x) => x !== c.id) : [...cs.characters, c.id] })} style={c.accent ? { borderColor: c.accent === "cyan" ? "var(--cyan-2)" : "var(--red-2)" } : undefined}>
                    {c.name}{scene.cast.includes(c.id) ? " · na cena" : ""}
                  </button>
                );
              })}
            </div>
          )}

          {view === 4 && (
            <>
              <label className="st-field">O que acontece neste momento (ação, emoção, contato)
                <textarea className="st-textarea" value={cs.description} onChange={(e) => { const v = classify(e.target.value); update({ ...cs, description: e.target.value, kind: v.kind }); }} placeholder="ex.: Kennedy pula do banco e aterrissa na frente do Bento, comemorando que achou a mala." />
              </label>
              <p className={`st-msg st-msg--${verdict.kind === "full" ? "error" : "info"}`}>
                <b>{verdict.kind === "full" ? "Pede animação completa" : "Cena ilustrada basta"}:</b> {verdict.reasons.join("; ")}.
              </p>
              <div className="st-transport">
                <span className="st-faint">Decisão final:</span>
                <button type="button" className="st-btn st-btn--sm" aria-pressed={cs.kind === "illustrated"} onClick={() => update({ ...cs, kind: "illustrated" })}>Ilustrada</button>
                <button type="button" className="st-btn st-btn--sm" aria-pressed={cs.kind === "full"} onClick={() => update({ ...cs, kind: "full" })}>Animação completa</button>
              </div>
              <div className="st-form">
                <label className="st-field">Expressão<input className="st-input" value={cs.expression} onChange={(e) => update({ ...cs, expression: e.target.value })} /></label>
                <label className="st-field">Corpo<input className="st-input" value={cs.body} onChange={(e) => update({ ...cs, body: e.target.value })} /></label>
                <label className="st-field">Movimento secundário<input className="st-input" value={cs.secondary} onChange={(e) => update({ ...cs, secondary: e.target.value })} placeholder="cabelo, jaqueta, acessórios" /></label>
                <label className="st-field">Fundo e efeitos<input className="st-input" value={cs.fx} onChange={(e) => update({ ...cs, fx: e.target.value })} /></label>
                <label className="st-field">Enquadramento<select className="st-select" value={cs.camera.shot} onChange={(e) => update({ ...cs, camera: { ...cs.camera, shot: e.target.value } })}>{SHOTS.map((s) => <option key={s}>{s}</option>)}</select></label>
                <label className="st-field">Movimento de câmera<select className="st-select" value={cs.camera.move} onChange={(e) => update({ ...cs, camera: { ...cs.camera, move: e.target.value } })}>{MOVES.map((s) => <option key={s}>{s}</option>)}</select></label>
                <label className="st-field">Duração (s)<input className="st-input" type="number" min={1} max={60} step={0.5} value={cs.duration} onChange={(e) => update({ ...cs, duration: Math.max(1, +e.target.value || 1) })} /></label>
              </div>
            </>
          )}

          {view === 5 && <Storyboard cs={cs} update={update} cast={cast} assets={mine} />}

          {view === 6 && <Breakdown cs={cs} update={update} />}

          {view === 7 && (
            <>
              <p className="st-muted">{cs.kind === "full" ? "Para animação completa: rig no Spine (tipo C), sequência por IA (D) ou tomada com Blender (E). Referência de movimento em vídeo ajuda em qualquer um." : "Cena ilustrada: uma camada por personagem, com parallax e movimento sutil (A ou B)."}</p>
              {linked ? (
                <p className="st-msg st-msg--ok">Projeto vinculado: {linked.name} (tipo {linked.type}, {ANIM_TYPES[linked.type].name}).</p>
              ) : (
                <div className="st-grid">
                  {((cs.kind === "full" ? ["C", "D", "E", "B"] : ["A", "B"]) as AnimType[]).map((t) => (
                    <div key={t} className="st-beat">
                      <h3>Tipo {t}. {ANIM_TYPES[t].name}</h3>
                      <p className="st-faint">{ANIM_TYPES[t].needs}</p>
                      <button type="button" className="st-btn st-btn--sm" onClick={() => makeProject(t)}>Criar projeto tipo {t}</button>
                    </div>
                  ))}
                </div>
              )}
              <h3>Referências de movimento</h3>
              <MediaStrip assets={mine.filter((a) => a.category === "motion")} />
              <Uploader meta={{ category: "motion", scene: cs.id, episode: cs.episode }} label="Enviar referência de movimento" hint="Vídeo de referência (MP4/WebM) ou GIF de alguém fazendo a ação." accept=".mp4,.webm,.gif" />
            </>
          )}

          {view === 8 && (
            linked ? (
              <>
                <p className="st-muted">A animação é feita no projeto vinculado, com a ferramenta do tipo {linked.type}: {ANIM_TYPES[linked.type].tool}.</p>
                <div><button type="button" className="st-btn st-btn--primary" onClick={() => router.push(`/studio/animacao?id=${linked.id}`)}>Abrir na Animação</button></div>
                {(linked.type === "D" || linked.type === "E") && <p className="st-msg st-msg--error">{linked.type === "D" ? "Comfy Cloud não está conectado ao site: gere pelo Claude Code (com sua autorização) e envie o vídeo no projeto." : "O Blender não roda aqui: renderize no seu computador e envie o vídeo no projeto."}</p>}
              </>
            ) : <Empty>Crie o projeto de animação no passo 7.</Empty>
          )}

          {view === 9 && <Review cs={cs} update={update} assets={(assets.items ?? []).filter((a) => a.kind === "video" && (a.scene === cs.id || (linked && a.project === linked.id)))} />}

          {view === 10 && (
            <>
              <ul className="st-list">
                <li className="st-row"><Pill state={cs.characters.length ? "done" : "todo"}>{cs.characters.length ? "ok" : "falta"}</Pill><div className="st-row__main"><b>Personagens escolhidos</b></div></li>
                <li className="st-row"><Pill state={cs.beats.length ? "done" : "todo"}>{cs.beats.length ? "ok" : "falta"}</Pill><div className="st-row__main"><b>Decupagem do movimento</b></div></li>
                <li className="st-row"><Pill state={linked ? "done" : "todo"}>{linked ? "ok" : "falta"}</Pill><div className="st-row__main"><b>Projeto de animação</b></div></li>
                <li className="st-row"><Pill state={cs.video ? "done" : "todo"}>{cs.video ? "ok" : "falta"}</Pill><div className="st-row__main"><b>Vídeo revisado</b></div></li>
              </ul>
              <div className="st-transport">
                <button type="button" className="st-btn st-btn--primary" disabled={Boolean(cs.approvedAt)} onClick={() => update({ ...cs, approvedAt: Date.now(), step: 10 })}>{cs.approvedAt ? `Aprovada em ${when(cs.approvedAt)}` : "Aprovar cutscene"}</button>
                <button type="button" className="st-btn" onClick={exportPackage}>Exportar pacote (JSON)</button>
                {cs.approvedAt && <button type="button" className="st-btn st-btn--ghost" onClick={() => update({ ...cs, approvedAt: undefined })}>Reabrir</button>}
              </div>
              <p className="st-faint">O pacote leva a decupagem, as escolhas de câmera e a lista de arquivos. O vídeo final é exportado na Animação (WebM) ou vem do Spine/Blender.</p>
            </>
          )}

          {view < 10 && <div><button type="button" className="st-btn st-btn--primary" onClick={advance}>Próximo passo</button></div>}
        </section>
      </div>
    </>
  );
}

function MediaStrip({ assets }: { assets: Asset[] }) {
  if (!assets.length) return <p className="st-faint">Nada enviado ainda.</p>;
  return (
    <div className="st-media">
      {assets.map((a) => (
        <div key={a.id} className="st-media__item" style={{ cursor: "default" }}>
          <span className="st-media__art">
            {/* eslint-disable-next-line @next/next/no-img-element -- local blob */}
            {a.kind === "video" ? <video src={assetUrl(a)} muted controls playsInline /> : <img src={assetUrl(a)} alt={a.name} />}
          </span>
          <span className="st-media__meta"><b>{a.name}</b></span>
        </div>
      ))}
    </div>
  );
}

function Storyboard({ cs, update, cast, assets }: { cs: Cutscene; update: (c: Cutscene) => void; cast: Cast[]; assets: Asset[] }) {
  const options = [
    ...cast.filter((c) => cs.characters.includes(c.id)).flatMap((c) => c.poses.map((p) => ({ v: p.src, label: `${c.name}: ${p.label}` }))),
    ...assets.filter((a) => a.kind === "image").map((a) => ({ v: `asset:${a.id}`, label: `Storyboard: ${a.name}` })),
  ];
  const src = (v?: string) => {
    if (!v) return null;
    if (!v.startsWith("asset:")) return v;
    const a = assets.find((x) => x.id === v.slice(6));
    return a ? assetUrl(a) : null;
  };
  const beats = cs.beats.length ? cs.beats : [];
  return (
    <>
      <p className="st-muted">Uma imagem por momento da ação. Use as poses do personagem ou envie quadros de storyboard. Gerar poses por IA só pelo Claude Code com o Comfy Cloud (gasta créditos).</p>
      <button type="button" className="st-btn st-btn--sm" disabled title="Comfy Cloud não conectado ao site">Gerar poses por IA (indisponível)</button>
      {!beats.length && <p className="st-msg st-msg--info">Ainda não há momentos. Na decupagem (passo 6) dá para sugerir a partir da descrição; aqui você pode criar os quadros já com base nela.</p>}
      {!beats.length && <div><button type="button" className="st-btn st-btn--sm" onClick={() => update({ ...cs, beats: suggestBeats(cs.description) })}>Criar momentos a partir da descrição</button></div>}
      <div className="st-grid">
        {beats.map((b, i) => (
          <div key={b.id} className="st-beat">
            <div className="st-compare" style={{ aspectRatio: "4/3" }}>
              {/* eslint-disable-next-line @next/next/no-img-element -- pose */}
              {src(b.pose) ? <img src={src(b.pose)!} alt={b.action} /> : <span className="st-faint" style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center" }}>Sem pose</span>}
            </div>
            <b>{i + 1}. {b.action}</b>
            <select className="st-select" value={b.pose ?? ""} aria-label={`Pose do momento ${i + 1}`} onChange={(e) => update({ ...cs, beats: cs.beats.map((x) => (x.id === b.id ? { ...x, pose: e.target.value || undefined } : x)) })}>
              <option value="">Escolha a pose</option>
              {options.map((o) => <option key={o.v} value={o.v}>{o.label}</option>)}
            </select>
          </div>
        ))}
      </div>
      <Uploader meta={{ category: "storyboard", scene: cs.id, episode: cs.episode }} label="Enviar quadros de storyboard" accept=".png,.jpg,.jpeg,.webp,.svg,.gif" />
    </>
  );
}

function Breakdown({ cs, update }: { cs: Cutscene; update: (c: Cutscene) => void }) {
  const total = cs.beats.reduce((n, b) => n + b.frames, 0);
  const set = (id: string, c: Partial<Beat>) => update({ ...cs, beats: cs.beats.map((b) => (b.id === id ? { ...b, ...c } : b)) });
  const move = (i: number, d: number) => {
    const b = [...cs.beats];
    const [x] = b.splice(i, 1);
    b.splice(Math.max(0, Math.min(b.length, i + d)), 0, x);
    update({ ...cs, beats: b });
  };
  return (
    <>
      <div className="st-transport">
        <button type="button" className="st-btn st-btn--sm" onClick={() => update({ ...cs, beats: suggestBeats(cs.description) })} disabled={!cs.description}>Sugerir a partir da descrição</button>
        <button type="button" className="st-btn st-btn--sm" onClick={() => update({ ...cs, beats: [...cs.beats, { id: uid(), action: "Novo momento", frames: 12, notes: "", principles: [] }] })}>Adicionar momento</button>
        <span className="st-faint">Total: {total} quadros ≈ {(total / 24).toFixed(1)}s a 24 fps (duração planejada: {cs.duration}s)</span>
      </div>
      {!cs.beats.length && <Empty>Sem momentos. Descreva a ação no passo 4 e use “Sugerir”, ou adicione à mão.</Empty>}
      {cs.beats.map((b, i) => (
        <div key={b.id} className="st-beat">
          <div className="st-form">
            <label className="st-field">Momento {i + 1}<input className="st-input" value={b.action} onChange={(e) => set(b.id, { action: e.target.value })} /></label>
            <label className="st-field">Quadros (24 fps)<input className="st-input" type="number" min={1} max={480} value={b.frames} onChange={(e) => set(b.id, { frames: Math.max(1, +e.target.value || 1) })} /></label>
          </div>
          <div className="st-chips" role="group" aria-label="Princípios de animação">
            {(Object.keys(PRINCIPLES) as Principle[]).map((p) => {
              const on = b.principles.includes(p);
              return <button key={p} type="button" className="st-chip" aria-pressed={on} onClick={() => set(b.id, { principles: on ? b.principles.filter((x) => x !== p) : [...b.principles, p] })}>{PRINCIPLES[p]}</button>;
            })}
          </div>
          <label className="st-field">Notas<input className="st-input" value={b.notes} onChange={(e) => set(b.id, { notes: e.target.value })} placeholder="peso, arco, o que atrasa (cabelo, jaqueta)" /></label>
          <div className="st-transport">
            <button type="button" className="st-btn st-btn--sm" onClick={() => move(i, -1)} disabled={i === 0}>Subir</button>
            <button type="button" className="st-btn st-btn--sm" onClick={() => move(i, 1)} disabled={i === cs.beats.length - 1}>Descer</button>
            <button type="button" className="st-btn st-btn--sm st-btn--danger" onClick={() => update({ ...cs, beats: cs.beats.filter((x) => x.id !== b.id) })}>Remover</button>
          </div>
        </div>
      ))}
    </>
  );
}

function Review({ cs, update, assets }: { cs: Cutscene; update: (c: Cutscene) => void; assets: Asset[] }) {
  const v = assets.find((a) => a.id === cs.video);
  const ref = useRef<HTMLVideoElement>(null);
  return (
    <>
      <label className="st-field">Vídeo para revisar
        <select className="st-select" value={cs.video ?? ""} onChange={(e) => update({ ...cs, video: e.target.value || undefined })}>
          <option value="">Escolha um vídeo</option>
          {assets.map((a) => <option key={a.id} value={a.id}>{a.name} · {when(a.createdAt)}</option>)}
        </select>
      </label>
      {v ? (
        <>
          <div className="st-stage"><video ref={ref} src={assetUrl(v)} controls playsInline /></div>
          <div className="st-transport">
            {[1, 0.5, 0.25].map((s) => <button key={s} type="button" className="st-btn st-btn--sm" onClick={() => ref.current && (ref.current.playbackRate = s)}>{s}×</button>)}
            <button type="button" className="st-btn st-btn--sm" onClick={() => { if (ref.current) { ref.current.pause(); ref.current.currentTime += 1 / 24; } }}>+1 quadro</button>
          </div>
          <p className="st-faint">Confira: antecipação antes do movimento, arcos, peso no contato, cabelo e roupa atrasando, e a identidade do personagem igual à referência.</p>
        </>
      ) : <Empty>Nenhum vídeo ainda. Exporte o WebM na Animação, ou envie o render do Spine, Blender ou Comfy.</Empty>}
      <Uploader meta={{ category: "cutscene", scene: cs.id, episode: cs.episode }} label="Enviar vídeo da cutscene" accept=".mp4,.webm" onSaved={(a) => update({ ...cs, video: a[0]?.id })} />
    </>
  );
}
