import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { EPISODES } from "@/content/episodes";
import { SPEAKERS } from "@/content/speakers";
// every cut-out pose in public/characters, kept in sync by scripts/station (bundled, so it works on serverless too)
import POSES from "../../../scripts/station/poses.json";

/** A character whose art lives in the project (public/characters), read at request time. */
export type ProjectCharacter = { id: string; name: string; color: string; height: number; poses: string[]; main: string; accent: "cyan" | "red" | "neutral" };
export type ReferenceSlot = { id: string; name: string; accent: "cyan" | "red"; identity: string; files: string[] };
export type EpisodeEntry = { number: number; title: string; scenes: { id: string; title: string; place: string; cast: string[]; context: string }[] };

const PUBLIC = join(process.cwd(), "public");
const TURN = ["front", "three-quarter", "side", "back"];
const EXPRESSIONS = ["laughing", "wink", "cheering", "fake-faint", "missed-you", "thinking", "proud", "mind-blown", "confused", "curious", "impressed", "skeptical", "hyped", "so-sure", "caught-wrong", "telling"];

export function poseGroups(poses: string[]) {
  return {
    turnaround: TURN.filter((p) => poses.includes(p)),
    expressions: poses.filter((p) => EXPRESSIONS.includes(p)),
    poses: poses.filter((p) => !TURN.includes(p) && !EXPRESSIONS.includes(p) && p !== "close"),
  };
}

export function projectCharacters(): ProjectCharacter[] {
  return Object.entries(SPEAKERS)
    .filter(([, s]) => s.art)
    .map(([id, s]) => {
      const poses = Object.keys(POSES).filter((k) => k.startsWith(`${s.art}/`)).map((k) => k.slice(s.art!.length + 1)).sort();
      return { id, name: s.name, color: s.color, height: s.height, poses, main: `/characters/${s.art}/${s.defaultPose}.webp`, accent: "neutral" as const };
    });
}

/**
 * The two reference characters the studio was briefed with. Their art is not in the project yet: the slots
 * list any files dropped into public/reference-assets/<id>/ and otherwise ask for them. Nothing is invented.
 */
export function referenceSlots(): ReferenceSlot[] {
  const slot = (id: string, name: string, accent: "cyan" | "red", identity: string): ReferenceSlot => {
    const dir = join(PUBLIC, "reference-assets", id);
    let found: string[] = [];
    try {
      found = existsSync(dir) ? readdirSync(dir) : [];
    } catch {
      found = [];
    }
    const files = found.filter((f) => /\.(png|jpe?g|webp)$/i.test(f)).map((f) => `/reference-assets/${id}/${f}`);
    return { id, name, accent, identity, files };
  };
  return [
    slot("masculino-00", "Personagem masculino (camisa 00)", "cyan", "Cabelo preto espetado; headset gamer azul iluminado; camisa esportiva preta com o número 00 em branco e listras brancas nas mangas; calça cargo preta larga; tênis vermelho, branco e preto; traços expressivos de anime; proporções jovens e estilizadas."),
    slot("feminina-rosa", "Personagem feminina (rosa vermelha)", "red", "Cabelo escuro, longo e ondulado; rosa vermelha grande no cabelo; argolas douradas; top cropped preto; jaqueta preta com bordado floral vermelho; calça preta com botões prateados na lateral; botas de cowboy vermelhas; traços expressivos de anime."),
  ];
}

export function episodeCatalog(): EpisodeEntry[] {
  return EPISODES.map((e) => ({ number: e.number, title: e.title, scenes: e.scenes.map((s) => ({ id: s.id, title: s.title, place: s.place, cast: s.cast, context: s.context })) }));
}

export type Integration = {
  id: "comfy" | "spine" | "blender" | "gemini";
  name: string;
  state: "connected" | "partial" | "disconnected" | "optional";
  status: string;
  auth: string;
  needs: string[];
  setup: string[];
  limits: string[];
};

/** What really works right now. Secrets are only checked for presence, never read out. */
export function integrations(): Integration[] {
  const has = (k: string) => Boolean(process.env[k]);
  const blenderPath = process.env.BLENDER_PATH;
  const blender = Boolean(blenderPath && existsSync(blenderPath));
  return [
    {
      id: "comfy",
      name: "Comfy Cloud",
      state: "disconnected",
      status: "Não conectado ao site. A geração funciona pelo Claude Code (plugin comfy-cloud, via MCP), depois de você instalar e entrar na conta.",
      auth: "OAuth no Claude Code, pela sua conta Comfy. O site nunca recebe essa credencial.",
      needs: ["Claude Code", "Conta Comfy Cloud", "Créditos de geração"],
      setup: ["/plugin marketplace add Comfy-Org/comfy-skills", "/plugin install comfy-cloud@comfy-skills", "/mcp  (escolha comfy-cloud e faça o login)"],
      limits: ["Cada geração gasta créditos: nada é gerado sem você autorizar.", "Os resultados entram no estúdio por upload, marcados como variação, sem substituir o original."],
    },
    {
      id: "spine",
      name: "Spine",
      state: "partial",
      status: "Player web instalado (@esotericsoftware/spine-player 4.3): o site toca exportações do Spine. O editor não roda no servidor.",
      auth: "Licença do Spine Editor (Essential ou Professional) no seu computador. Os runtimes do Spine exigem licença do editor para uso.",
      needs: ["Spine Editor 4.3 no seu computador", "Exportação JSON ou binária + .atlas + imagens"],
      setup: ["Skill instalada em .claude/skills/spine-animation (npx skills add zxzAndyMAC/Spine-SKILL --skill spine-animation --agent claude-code)", "Exporte do Spine 4.3 e envie os arquivos na aba Animação, tipo C."],
      limits: ["A skill dá instruções ao agente; ela não cria rigs sem o editor e sem a arte separada em partes.", "Exportações de outra versão do Spine (4.2 ou anterior) não abrem no player 4.3."],
    },
    {
      id: "blender",
      name: "Blender",
      state: blender ? "connected" : "disconnected",
      status: blender ? "Blender encontrado em BLENDER_PATH." : "Blender não encontrado neste ambiente. Ele roda no seu computador; o site revisa o vídeo renderizado.",
      auth: "Não precisa de conta.",
      needs: ["Blender 5.2 LTS ou mais novo"],
      setup: ["Instale o Blender 5.2+ no seu computador", "/plugin marketplace add EL4CTEO/blender-skills", "/plugin install blender-agent-skills@blender-agent-skills"],
      limits: ["Use só em tomadas especiais (câmera, profundidade, luz). Cenas comuns ficam no canvas do site.", "As skills do Blender não foram instaladas porque o Blender não está disponível aqui."],
    },
    {
      id: "gemini",
      name: "Gemini (opcional, spine-animation-ai)",
      state: has("GEMINI_API_KEY") ? "partial" : "optional",
      status: has("GEMINI_API_KEY") ? "Chave configurada no servidor. O pipeline spine-animation-ai continua não instalado (veja a licença)." : "Não configurado. Só seria usado pelo pipeline opcional spine-animation-ai.",
      auth: "Variável de servidor GEMINI_API_KEY (nunca no front-end, nunca no repositório).",
      needs: ["Python 3", "Chave da API Gemini", "Licença comercial se o projeto for comercial"],
      setup: ["Leia a licença PolyForm Noncommercial 1.0.0 do repositório GenielabsOpenSource/spine-animation-ai antes de usar."],
      limits: ["Licença não comercial: não pode entrar em projeto comercial sem licença à parte.", "Separação automática em partes do corpo depende da chave Gemini."],
    },
  ];
}
