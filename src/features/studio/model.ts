/**
 * The studio's pure model: animation projects, keyframes and their interpolation, cutscene planning
 * and asset sorting. No browser APIs here, so all of it is unit-tested (model.test.ts).
 */

export type Ease = "linear" | "in" | "out" | "inOut" | "hold";
export type Key = { t: number; x: number; y: number; scale: number; rot: number; opacity: number; ease: Ease };
export type Pose = Omit<Key, "t" | "ease">;

/** The five kinds of animation, each with its own tools; they do not share requirements. */
export type AnimType = "A" | "B" | "C" | "D" | "E";
export const ANIM_TYPES: Record<AnimType, { name: string; tool: string; needs: string }> = {
  A: { name: "Cena ilustrada com movimento sutil", tool: "Navegador (canvas)", needs: "Uma ilustração do personagem e um fundo." },
  B: { name: "Cena 2.5D com parallax", tool: "Navegador (canvas)", needs: "Camadas separadas (fundo, meio, frente, personagem) com profundidade." },
  C: { name: "Animação esquelética (Spine)", tool: "Spine Editor + player web", needs: "Exportação do Spine: .json (ou .skel), .atlas e as imagens do atlas." },
  D: { name: "Sequência curta gerada por IA", tool: "Comfy Cloud (pelo Claude Code)", needs: "Comfy Cloud conectado e autorização para gastar créditos. O site só revisa o vídeo." },
  E: { name: "Cena cinematográfica com Blender", tool: "Blender 5.2+", needs: "Blender instalado no seu computador. O site revisa o render (MP4/WebM)." },
};

export type Layer = { id: string; label: string; src: string; depth: number; keys: Key[]; idle: { breathe: number; sway: number } };
export type Project = {
  id: string;
  name: string;
  type: AnimType;
  duration: number;
  fps: number;
  width: number;
  height: number;
  camera: Key[];
  layers: Layer[];
  /** Spine export files (asset ids) for type C; a rendered video asset for D and E. */
  spine?: { skeleton?: string; atlas?: string; images: string[]; animation?: string };
  video?: string;
  cutscene?: string;
  createdAt: number;
  updatedAt: number;
};

export const REST: Pose = { x: 0, y: 0, scale: 1, rot: 0, opacity: 1 };

export function ease(kind: Ease, u: number): number {
  const v = Math.min(1, Math.max(0, u));
  if (kind === "hold") return 0;
  if (kind === "in") return v * v * v;
  if (kind === "out") return 1 - (1 - v) ** 3;
  if (kind === "inOut") return v < 0.5 ? 4 * v * v * v : 1 - (-2 * v + 2) ** 3 / 2;
  return v;
}

/** The pose at time t: before the first key it holds the first, after the last it holds the last. The ease of a key shapes the way out of it. */
export function sample(keys: Key[], t: number, rest: Pose = REST): Pose {
  if (!keys.length) return { ...rest };
  const ks = [...keys].sort((a, b) => a.t - b.t);
  if (t <= ks[0].t) return pick(ks[0]);
  const last = ks[ks.length - 1];
  if (t >= last.t) return pick(last);
  const i = ks.findIndex((k) => k.t > t) - 1;
  const a = ks[i];
  const b = ks[i + 1];
  const u = ease(a.ease, (t - a.t) / (b.t - a.t || 1));
  const mix = (p: number, q: number) => p + (q - p) * u;
  return { x: mix(a.x, b.x), y: mix(a.y, b.y), scale: mix(a.scale, b.scale), rot: mix(a.rot, b.rot), opacity: mix(a.opacity, b.opacity) };
}
const pick = (k: Key): Pose => ({ x: k.x, y: k.y, scale: k.scale, rot: k.rot, opacity: k.opacity });

/**
 * Where a layer is drawn at time t: its own keys, the camera moved by depth (parallax: depth 0 is the far
 * background and barely moves, depth 1 moves with the camera), and the idle motion of a living character.
 */
export function layerAt(project: Project, layer: Layer, t: number): Pose & { scaleY: number } {
  const own = sample(layer.keys, t);
  const cam = sample(project.camera, t);
  const d = Math.max(0, Math.min(1, layer.depth));
  const breathe = layer.idle.breathe * Math.sin((t / 3.2) * Math.PI * 2);
  const sway = layer.idle.sway * Math.sin((t / 4.6) * Math.PI * 2);
  const zoom = 1 + (cam.scale - 1) * (0.35 + 0.65 * d);
  return {
    x: own.x - cam.x * (0.15 + 0.85 * d),
    y: own.y - cam.y * (0.15 + 0.85 * d),
    scale: own.scale * zoom,
    scaleY: 1 + breathe,
    rot: own.rot + sway + cam.rot,
    opacity: own.opacity,
  };
}

export const frameCount = (p: Project) => Math.max(1, Math.round(p.duration * p.fps));
export const snap = (p: Project, t: number) => Math.round(t * p.fps) / p.fps;

/** Inserts or replaces the key at time t (one key per frame). */
export function setKey(keys: Key[], key: Key, fps: number): Key[] {
  const same = (k: Key) => Math.round(k.t * fps) === Math.round(key.t * fps);
  return [...keys.filter((k) => !same(k)), key].sort((a, b) => a.t - b.t);
}

/** Times of every key in the project, for jumping between them. */
export function keyTimes(p: Project): number[] {
  return [...new Set([...p.camera, ...p.layers.flatMap((l) => l.keys)].map((k) => k.t))].sort((a, b) => a - b);
}

export function newProject(name: string, type: AnimType, layers: Layer[] = []): Project {
  const now = Date.now();
  return { id: uid(), name, type, duration: 4, fps: 24, width: 1280, height: 720, camera: [], layers, createdAt: now, updatedAt: now };
}

export function newLayer(label: string, src: string, depth: number, character = false): Layer {
  return { id: uid(), label, src, depth, keys: [], idle: character ? { breathe: 0.012, sway: 0.6 } : { breathe: 0, sway: 0 } };
}

export const uid = () => Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-4);

// ------------------------------------------------------------------ cutscenes

export type Principle = "anticipation" | "timing" | "spacing" | "follow" | "overlap" | "arcs" | "weight" | "balance" | "squash" | "secondary";
export const PRINCIPLES: Record<Principle, string> = {
  anticipation: "Antecipação",
  timing: "Timing",
  spacing: "Espaçamento",
  follow: "Continuidade (follow-through)",
  overlap: "Ação sobreposta",
  arcs: "Arcos",
  weight: "Peso",
  balance: "Equilíbrio",
  squash: "Comprimir e esticar",
  secondary: "Movimento secundário",
};

export type Beat = { id: string; action: string; frames: number; pose?: string; notes: string; principles: Principle[] };
export type ShotKind = "illustrated" | "full";
export type Cutscene = {
  id: string;
  title: string;
  episode: number;
  sceneId: string;
  characters: string[];
  description: string;
  kind: ShotKind;
  beats: Beat[];
  camera: { shot: string; move: string };
  duration: number;
  expression: string;
  body: string;
  secondary: string;
  fx: string;
  step: number;
  project?: string;
  video?: string;
  approvedAt?: number;
  createdAt: number;
  updatedAt: number;
};

export const STEPS = [
  "Escolher o episódio",
  "Escolher a cena",
  "Escolher os personagens",
  "Analisar a ação",
  "Poses-chave",
  "Decupagem do movimento",
  "Rig ou referência de movimento",
  "Gerar a animação",
  "Revisar",
  "Aprovar e exportar",
] as const;

const FULL_ACTIONS: [RegExp, string][] = [
  [/\b(pul|salt|jump|aterriss|land)/i, "salto e aterrissagem"],
  [/\b(abra[cç]|hug|embrac)/i, "abraço (contato físico)"],
  [/\b(luta|briga|soco|chute|fight|punch|kick)/i, "luta"],
  [/\b(entrada|chega|entra|entrance|arriv)/i, "entrada de personagem"],
  [/\b(revela|descobre|reveal)/i, "revelação importante"],
  [/\b(comemora|celebra|festeja|danç|celebrat|danc)/i, "comemoração"],
  [/\b(corre|correndo|persegu|run|chase)/i, "corrida"],
  [/\b(cai|queda|trope[çc]|fall|trip)/i, "queda"],
  [/\b(chora|lágrima|emocion|cry|tears)/i, "momento emocional forte"],
  [/\b(empurra|puxa|segura|carrega|push|pull|carry|lift)/i, "interação física"],
];

/** Does this moment need full animation, or is an illustrated scene with subtle motion enough? Says why. */
export function classify(description: string): { kind: ShotKind; reasons: string[] } {
  const reasons = FULL_ACTIONS.filter(([re]) => re.test(description)).map(([, why]) => why);
  return reasons.length ? { kind: "full", reasons } : { kind: "illustrated", reasons: ["sem ação física grande: ilustração com piscar, boca, cabeça e parallax basta"] };
}

/** The usual breakdown of a full-body action, as a starting point the animator edits. */
export function suggestBeats(description: string, fps = 24): Beat[] {
  const b = (action: string, seconds: number, principles: Principle[], notes = ""): Beat => ({ id: uid(), action, frames: Math.round(seconds * fps), notes, principles });
  const { reasons } = classify(description);
  if (reasons.includes("salto e aterrissagem"))
    return [
      b("Pose inicial, peso nos dois pés", 0.3, ["balance", "weight"]),
      b("Antecipação: agacha, braços para trás", 0.25, ["anticipation", "squash"]),
      b("Impulso: corpo estica, braços sobem", 0.12, ["squash", "arcs", "spacing"]),
      b("Ápice no ar, cabelo e roupa ainda subindo", 0.2, ["arcs", "overlap", "secondary"]),
      b("Contato: pés tocam o chão", 0.08, ["timing", "weight"]),
      b("Amortecimento: joelhos dobram, corpo comprime", 0.18, ["squash", "weight", "follow"]),
      b("Recupera e assenta, cabelo acompanha", 0.35, ["follow", "secondary", "balance"]),
    ];
  if (reasons.includes("abraço (contato físico)"))
    return [
      b("Olhares se encontram, pausa", 0.5, ["timing"]),
      b("Antecipação: um respira e abre os braços", 0.3, ["anticipation"]),
      b("Aproximação em arco", 0.45, ["arcs", "spacing"]),
      b("Contato: braços fecham, corpos comprimem um pouco", 0.15, ["squash", "weight"]),
      b("Abraço segura; cabelo e jaqueta assentam", 0.8, ["follow", "overlap", "secondary"]),
    ];
  return [
    b("Pose inicial clara", 0.4, ["balance"]),
    b("Antecipação na direção oposta", 0.25, ["anticipation"]),
    b("Ação principal", 0.4, ["timing", "arcs", "spacing"]),
    b("Continuidade e assentamento", 0.4, ["follow", "overlap", "secondary"]),
  ];
}

export function newCutscene(episode: number, sceneId: string, title: string): Cutscene {
  const now = Date.now();
  return { id: uid(), title, episode, sceneId, characters: [], description: "", kind: "illustrated", beats: [], camera: { shot: "plano médio", move: "parada" }, duration: 4, expression: "", body: "", secondary: "", fx: "", step: 1, createdAt: now, updatedAt: now };
}

// ------------------------------------------------------------------ assets

export type AssetKind = "image" | "svg" | "gif" | "video" | "spine" | "other";
export type AssetCategory = "reference" | "expression" | "pose" | "turnaround" | "anatomy" | "bodypart" | "background" | "storyboard" | "motion" | "cutscene" | "spine" | "export" | "other";
export const CATEGORIES: Record<AssetCategory, string> = {
  reference: "Referência original",
  expression: "Expressão",
  pose: "Pose",
  turnaround: "Turnaround",
  anatomy: "Articulação / anatomia",
  bodypart: "Parte do corpo",
  background: "Fundo / camada",
  storyboard: "Storyboard",
  motion: "Referência de movimento",
  cutscene: "Cutscene",
  spine: "Projeto Spine",
  export: "Exportação",
  other: "Outro",
};

export const ACCEPT = ".png,.jpg,.jpeg,.webp,.svg,.gif,.mp4,.webm,.json,.skel,.atlas,.spine";

export function kindOf(name: string, mime = ""): AssetKind {
  const ext = name.toLowerCase().split(".").pop() ?? "";
  if (ext === "svg" || mime === "image/svg+xml") return "svg";
  if (ext === "gif") return "gif";
  if (["png", "jpg", "jpeg", "webp"].includes(ext) || mime.startsWith("image/")) return "image";
  if (["mp4", "webm"].includes(ext) || mime.startsWith("video/")) return "video";
  if (["json", "skel", "atlas", "spine"].includes(ext)) return "spine";
  return "other";
}

export function accepted(name: string, mime = ""): boolean {
  return kindOf(name, mime) !== "other";
}
