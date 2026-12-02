"use client";
import Link from "next/link";
import { useState } from "react";
import type { ProjectCharacter, ReferenceSlot } from "./catalog";
import { type CharacterDoc, assetUrl, put, useStore } from "./db";
import { uid } from "./model";
import { Empty, Loading, Pill } from "./ui";

export function CharacterLibrary({ characters, slots }: { characters: ProjectCharacter[]; slots: ReferenceSlot[] }) {
  const docs = useStore("characters");
  const assets = useStore("assets");
  const [q, setQ] = useState("");
  const [creating, setCreating] = useState(false);
  const custom = (docs.items ?? []).filter((c) => !c.builtIn);
  const match = (name: string) => name.toLowerCase().includes(q.toLowerCase());
  const mainOf = (id: string) => (assets.items ?? []).find((a) => a.character === id && a.category === "reference" && a.kind === "image");
  const refCount = (id: string) => (assets.items ?? []).filter((a) => a.character === id).length;

  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker">Biblioteca</p>
          <h1>Personagens</h1>
          <p>Cada personagem guarda a referência original, que nunca é substituída, e junta poses, expressões, partes do corpo e rigs.</p>
        </div>
        <div className="st-transport">
          <input className="st-input" type="search" placeholder="Buscar personagem" aria-label="Buscar personagem" value={q} onChange={(e) => setQ(e.target.value)} style={{ width: 200 }} />
          <button type="button" className="st-btn st-btn--primary" onClick={() => setCreating((v) => !v)}>{creating ? "Cancelar" : "Novo personagem"}</button>
        </div>
      </header>
      {docs.error && <p className="st-msg st-msg--error">{docs.error}</p>}
      {creating && <NewCharacter onDone={() => setCreating(false)} />}

      <section className="st-panel" aria-labelledby="c-ref">
        <div className="st-panel__head">
          <h2 id="c-ref">Personagens de referência do estúdio</h2>
          <span className="st-faint">Masculino em ciano, feminina em vermelho</span>
        </div>
        <div className="st-grid">
          {slots.filter((s) => match(s.name)).map((s) => {
            const local = mainOf(`ref:${s.id}`);
            const img = s.files[0] ?? (local ? assetUrl(local) : null);
            return (
              <Link key={s.id} href={`/studio/personagens/ref:${s.id}`} className="st-card" data-accent={s.accent}>
                <div className="st-card__art">
                  {/* eslint-disable-next-line @next/next/no-img-element -- reference art */}
                  {img ? <img src={img} alt="" /> : <span className="st-faint" style={{ padding: 16, textAlign: "center" }}>Aguardando a imagem original. Abra para enviar.</span>}
                </div>
                <div className="st-card__body">
                  <h3>{s.name}</h3>
                  <p className="st-faint">{s.identity.slice(0, 110)}…</p>
                  <div><Pill state={img ? "connected" : "disconnected"}>{img ? "Referência carregada" : "Sem referência"}</Pill></div>
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      <section className="st-panel" aria-labelledby="c-proj">
        <div className="st-panel__head">
          <h2 id="c-proj">Elenco dos episódios</h2>
          <span className="st-faint">{characters.length} personagens com arte no projeto</span>
        </div>
        <div className="st-grid">
          {characters.filter((c) => match(c.name)).map((c) => (
            <Link key={c.id} href={`/studio/personagens/${c.id}`} className="st-card">
              <div className="st-card__art">
                {/* eslint-disable-next-line @next/next/no-img-element -- static cut-out */}
                <img src={c.main} alt="" loading="lazy" />
              </div>
              <div className="st-card__body">
                <h3>{c.name}</h3>
                <p className="st-faint">{c.poses.length} poses no projeto · {refCount(c.id)} arquivos enviados</p>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="st-panel" aria-labelledby="c-new">
        <h2 id="c-new">Personagens criados no estúdio</h2>
        {docs.loading ? <Loading /> : custom.filter((c) => match(c.name)).length ? (
          <div className="st-grid">
            {custom.filter((c) => match(c.name)).map((c) => {
              const main = mainOf(c.id);
              return (
                <Link key={c.id} href={`/studio/personagens/${c.id}`} className="st-card" data-accent={c.accent}>
                  <div className="st-card__art">
                    {/* eslint-disable-next-line @next/next/no-img-element -- local blob */}
                    {main ? <img src={assetUrl(main)} alt="" /> : <span className="st-faint">Sem referência ainda</span>}
                  </div>
                  <div className="st-card__body">
                    <h3>{c.name}</h3>
                    <p className="st-faint">{c.style || "Estilo não descrito"}</p>
                  </div>
                </Link>
              );
            })}
          </div>
        ) : (
          <Empty>Nenhum personagem novo. Use “Novo personagem” para cadastrar um e enviar as referências.</Empty>
        )}
      </section>
    </>
  );
}

function NewCharacter({ onDone }: { onDone: () => void }) {
  const [f, setF] = useState({ name: "", identity: "", style: "", clothing: "", accent: "neutral" as CharacterDoc["accent"] });
  const [err, setErr] = useState<string | null>(null);
  async function save(e: React.FormEvent) {
    e.preventDefault();
    if (!f.name.trim()) return setErr("Dê um nome ao personagem.");
    try {
      await put("characters", { id: `c-${uid()}`, ...f, name: f.name.trim(), palette: [], builtIn: false, createdAt: Date.now() });
      onDone();
    } catch (x) {
      setErr((x as Error).message);
    }
  }
  return (
    <form className="st-panel" onSubmit={save} aria-label="Novo personagem">
      <h2>Novo personagem</h2>
      <div className="st-form">
        <label className="st-field">Nome<input className="st-input" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} required /></label>
        <label className="st-field">Estilo visual<input className="st-input" value={f.style} onChange={(e) => setF({ ...f, style: e.target.value })} placeholder="ex.: anime estilizado, traço limpo" /></label>
        <label className="st-field">Cor de destaque
          <select className="st-select" value={f.accent} onChange={(e) => setF({ ...f, accent: e.target.value as CharacterDoc["accent"] })}>
            <option value="neutral">Neutra</option><option value="cyan">Ciano</option><option value="red">Vermelho</option>
          </select>
        </label>
      </div>
      <label className="st-field">Identidade (o que nunca pode mudar)<textarea className="st-textarea" value={f.identity} onChange={(e) => setF({ ...f, identity: e.target.value })} /></label>
      <label className="st-field">Roupas<textarea className="st-textarea" value={f.clothing} onChange={(e) => setF({ ...f, clothing: e.target.value })} /></label>
      {err && <p className="st-msg st-msg--error">{err}</p>}
      <div><button className="st-btn st-btn--primary" type="submit">Cadastrar</button></div>
    </form>
  );
}
