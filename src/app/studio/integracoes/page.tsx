import { integrations } from "@/features/studio/catalog";

export const dynamic = "force-dynamic";

const LABEL = { connected: "Conectado", partial: "Parcial", disconnected: "Desconectado", optional: "Opcional" } as const;

const SKILLS = [
  { name: "spine-animation", where: ".claude/skills/spine-animation (projeto)", state: "connected", note: "Instalada com SKILL.md, referências e metadados do agente." },
  { name: "comfy-cloud (plugin)", where: "Claude Code → /plugin", state: "disconnected", note: "Precisa ser instalado e autenticado por você (comandos abaixo)." },
  { name: "blender-agent-skills (plugin)", where: "Claude Code → /plugin", state: "disconnected", note: "Não instalado: o Blender 5.2+ não está disponível neste ambiente." },
  { name: "spine-animation-ai", where: "—", state: "optional", note: "Opcional e não instalado: licença PolyForm Noncommercial e chave Gemini." },
  { name: "anatomy", where: "~/.claude/skills/anatomy", state: "connected", note: "Mantida. Serve para ilustrações técnicas isométricas (objetos), não para rigar personagens." },
] as const;

export default function IntegrationsPage() {
  const list = integrations();
  return (
    <>
      <header className="st-head">
        <div>
          <p className="st-kicker">Configuração</p>
          <h1>Integrações</h1>
          <p>O que está funcionando de verdade. Chaves e logins ficam no servidor ou no Claude Code; nenhuma credencial aparece aqui.</p>
        </div>
      </header>
      <div className="st-grid st-grid--wide">
        {list.map((i) => (
          <section key={i.id} className="st-panel" aria-labelledby={`i-${i.id}`} style={i.state === "disconnected" ? { borderColor: "var(--red-2)" } : i.state === "connected" ? { borderColor: "#2d6b4f" } : undefined}>
            <div className="st-panel__head">
              <h2 id={`i-${i.id}`}>{i.name}</h2>
              <span className="st-pill" data-state={i.state}>{LABEL[i.state]}</span>
            </div>
            <p>{i.status}</p>
            <p className="st-faint"><b>Autenticação:</b> {i.auth}</p>
            <div>
              <h3>Precisa de</h3>
              <ul className="st-faint" style={{ margin: "4px 0 0", paddingLeft: 18 }}>{i.needs.map((n) => <li key={n}>{n}</li>)}</ul>
            </div>
            <div>
              <h3>Como configurar</h3>
              <div style={{ display: "grid", gap: 4, marginTop: 4 }}>{i.setup.map((s) => <code key={s} className="st-code">{s}</code>)}</div>
            </div>
            <div>
              <h3>Limitações</h3>
              <ul className="st-faint" style={{ margin: "4px 0 0", paddingLeft: 18 }}>{i.limits.map((n) => <li key={n}>{n}</li>)}</ul>
            </div>
          </section>
        ))}
      </div>
      <section className="st-panel" aria-labelledby="skills">
        <h2 id="skills">Skills do Claude Code</h2>
        <ul className="st-list">
          {SKILLS.map((s) => (
            <li key={s.name} className="st-row">
              <div className="st-row__main"><b>{s.name}</b><span className="st-faint">{s.where} · {s.note}</span></div>
              <span className="st-pill" data-state={s.state}>{LABEL[s.state]}</span>
            </li>
          ))}
        </ul>
        <p className="st-faint">Detalhes e comandos em docs/estudio-2.5d.md.</p>
      </section>
    </>
  );
}
