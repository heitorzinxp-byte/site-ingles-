"use client";
import Link from "next/link";
import type { EpisodeEntry, Integration, ProjectCharacter, ReferenceSlot } from "./catalog";
import { useStore } from "./db";
import { ANIM_TYPES, STEPS } from "./model";
import { Empty, Loading, Pill, Thumb, when } from "./ui";

const STATE_LABEL = { connected: "Conectado", partial: "Parcial", disconnected: "Desconectado", optional: "Opcional" } as const;

export function Dashboard({ characters, slots, episodes, links }: { characters: ProjectCharacter[]; slots: ReferenceSlot[]; episodes: EpisodeEntry[]; links: Integration[] }) {
  const projects = useStore("projects");
  const cutscenes = useStore("cutscenes");
  const assets = useStore("assets");
  const custom = useStore("characters");
  const error = projects.error ?? cutscenes.error ?? assets.error;

  const cs = cutscenes.items ?? [];
  const open = cs.filter((c) => !c.approvedAt);
  const exports = (assets.items ?? []).filter((a) => a.category === "export");
  const refs = (assets.items ?? []).filter((a) => a.kind === "image" && a.category !== "export");
  const scenes = episodes.reduce((n, e) => n + e.scenes.length, 0);
  const special = cs.filter((c) => c.kind === "full").length;

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker">Painel de produção</p>
          <h1>Estúdio 2.5D</h1>
          <p>Cenas comuns dos episódios ficam ilustradas, com movimento sutil. Só os momentos importantes viram cutscenes com animação completa.</p>
        </div>
        <div className="st-transport">
          <Link className="st-btn st-btn--primary" href="/studio/cutscenes">Nova cutscene</Link>
          <Link className="st-btn" href="/studio/animacao">Abrir animação</Link>
        </div>
      </header>
      {error && <p className="st-msg st-msg--error">{error}</p>}

      <section className="st-stats" aria-label="Números">
        <div className="st-stat"><b>{projects.items?.length ?? "–"}</b><span>projetos de animação</span></div>
        <div className="st-stat"><b>{characters.length + slots.length + (custom.items?.filter((c) => !c.builtIn).length ?? 0)}</b><span>personagens</span></div>
        <div className="st-stat"><b>{cs.length}</b><span>cutscenes ({special} com animação completa)</span></div>
        <div className="st-stat"><b>{assets.items?.length ?? "–"}</b><span>arquivos no estúdio</span></div>
        <div className="st-stat"><b>{exports.length}</b><span>exportações</span></div>
      </section>

      <div className="st-split">
        <section className="st-panel" aria-labelledby="d-prod">
          <div className="st-panel__head">
            <h2 id="d-prod">Produção</h2>
          </div>
          <div className="st-grid">
            <div className="st-beat">
              <Pill state="optional">Episódios</Pill>
              <h3>Cenas comuns</h3>
              <p className="st-muted">{episodes.length} episódios, {scenes} cenas. Ilustração, piscar, boca, cabeça, zoom e parallax no palco 3D do curso.</p>
              <Link className="st-btn st-btn--sm" href="/">Ver os episódios</Link>
            </div>
            <div className="st-beat">
              <Pill state="partial">Produção especial</Pill>
              <h3>Cutscenes</h3>
              <p className="st-muted">{open.length} em andamento, {cs.length - open.length} aprovadas. Corpo inteiro, Spine, IA ou Blender, com decupagem.</p>
              <Link className="st-btn st-btn--sm" href="/studio/cutscenes">Abrir cutscenes</Link>
            </div>
          </div>

          <h3>Tarefas de animação</h3>
          {cutscenes.loading ? <Loading /> : open.length ? (
            <ul className="st-list">
              {open.slice(0, 6).map((c) => (
                <li key={c.id} className="st-row">
                  <Pill state="doing">{c.step}/10</Pill>
                  <div className="st-row__main">
                    <b>{c.title}</b>
                    <span className="st-faint">Próximo passo: {STEPS[Math.min(c.step, 10) - 1]}</span>
                  </div>
                  <div className="st-progress" style={{ width: 90 }}><span style={{ width: `${c.step * 10}%` }} /></div>
                  <Link className="st-btn st-btn--sm" href={`/studio/cutscenes?id=${c.id}`}>Abrir</Link>
                </li>
              ))}
            </ul>
          ) : (
            <Empty>Nenhuma tarefa aberta. Crie uma cutscene para um momento importante de um episódio.</Empty>
          )}

          <h3>Projetos de animação</h3>
          {projects.loading ? <Loading /> : projects.items?.length ? (
            <ul className="st-list">
              {projects.items.slice(0, 5).map((p) => (
                <li key={p.id} className="st-row">
                  <Pill state="optional">Tipo {p.type}</Pill>
                  <div className="st-row__main">
                    <b>{p.name}</b>
                    <span className="st-faint">{ANIM_TYPES[p.type].name} · {p.duration}s · editado {when(p.updatedAt)}</span>
                  </div>
                  <Link className="st-btn st-btn--sm" href={`/studio/animacao?id=${p.id}`}>Abrir</Link>
                </li>
              ))}
            </ul>
          ) : (
            <Empty>Nenhum projeto ainda.</Empty>
          )}
        </section>

        <div style={{ display: "grid", gap: 14 }}>
          <section className="st-panel" aria-labelledby="d-int">
            <div className="st-panel__head">
              <h2 id="d-int">Integrações</h2>
              <Link className="st-btn st-btn--sm st-btn--ghost" href="/studio/integracoes">Detalhes</Link>
            </div>
            <ul className="st-list">
              {links.map((l) => (
                <li key={l.id} className="st-row">
                  <div className="st-row__main"><b>{l.name}</b></div>
                  <Pill state={l.state}>{STATE_LABEL[l.state]}</Pill>
                </li>
              ))}
            </ul>
          </section>

          <section className="st-panel" aria-labelledby="d-ref">
            <h2 id="d-ref">Referências recentes</h2>
            {assets.loading ? <Loading /> : refs.length ? (
              <div className="st-media">
                {refs.slice(0, 6).map((a) => (
                  <Link key={a.id} href="/studio/arquivos" className="st-media__item">
                    <span className="st-media__art"><Thumb asset={a} className="" /></span>
                    <span className="st-media__meta"><b>{a.name}</b><span className="st-tag">{when(a.createdAt)}</span></span>
                  </Link>
                ))}
              </div>
            ) : (
              <Empty>Nenhuma imagem enviada ainda. As artes do projeto estão em Personagens.</Empty>
            )}
          </section>

          <section className="st-panel" aria-labelledby="d-exp">
            <h2 id="d-exp">Exportações recentes</h2>
            {exports.length ? (
              <ul className="st-list">
                {exports.slice(0, 5).map((a) => (
                  <li key={a.id} className="st-row"><div className="st-row__main"><b>{a.name}</b><span className="st-faint">{when(a.createdAt)}</span></div></li>
                ))}
              </ul>
            ) : (
              <p className="st-faint">Nada exportado ainda. Vídeos WebM, quadros PNG e pacotes de cutscene aparecem aqui.</p>
            )}
          </section>
        </div>
      </div>
    </>
  );
}
