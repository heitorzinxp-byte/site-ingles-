import { checkFree, pickRoute } from "./checkAnswer";
import type { Beat, Episode, Friend, Interactive } from "./types";

type Frame = { beats: Beat[]; i: number };

export type PlayerState = {
  scene: number;
  stack: Frame[];
  friendship: Partial<Record<Friend, number>>;
  decisions: Record<string, number>;
  attempts: Record<string, number>;
  done: boolean;
};

export function start(episode: Episode, scene = 0): PlayerState {
  const s = Math.min(Math.max(scene, 0), episode.scenes.length - 1);
  return normalize(episode, {
    scene: s,
    stack: [{ beats: episode.scenes[s].beats, i: 0 }],
    friendship: {},
    decisions: {},
    attempts: {},
    done: false,
  });
}

/** Drops finished frames and moves to the next scene when one ends. */
function normalize(episode: Episode, state: PlayerState): PlayerState {
  const stack = state.stack.map((f) => ({ ...f }));
  let scene = state.scene;
  for (;;) {
    while (stack.length && stack[stack.length - 1].i >= stack[stack.length - 1].beats.length) stack.pop();
    if (stack.length) return { ...state, scene, stack };
    if (scene + 1 >= episode.scenes.length) return { ...state, scene, stack, done: true };
    scene += 1;
    stack.push({ beats: episode.scenes[scene].beats, i: 0 });
  }
}

export function current(state: PlayerState): Beat | null {
  if (state.done) return null;
  const top = state.stack[state.stack.length - 1];
  return top ? top.beats[top.i] ?? null : null;
}

/** Moves past the current beat, then plays `insert` (reactions, consequences) before what came next. */
function moveOn(episode: Episode, state: PlayerState, insert: Beat[] = []): PlayerState {
  const stack = state.stack.map((f) => ({ ...f }));
  stack[stack.length - 1].i += 1;
  if (insert.length) stack.push({ beats: insert, i: 0 });
  return normalize(episode, { ...state, stack });
}

/** Lines and notes: go to the next beat. Questions wait for an answer. */
export function next(episode: Episode, state: PlayerState): PlayerState {
  const beat = current(state);
  if (!beat || isQuestion(beat)) return state;
  return moveOn(episode, state);
}

export function isQuestion(b: Beat): b is Interactive {
  return b.kind === "choice" || b.kind === "order" || b.kind === "free" || b.kind === "decision";
}

const bare = (s: string) => s.toLowerCase().replace(/[^a-z0-9' ]+/g, " ").replace(/\s+/g, " ").trim();

export type Answer =
  | { type: "choose"; option: number }
  | { type: "arrange"; words: string[] }
  | { type: "submit"; text: string }
  | { type: "decide"; option: number }
  | { type: "reveal" };

export type Outcome = { state: PlayerState; result: "right" | "wrong" | "decided" | "revealed" | "ignored"; reason?: string };

function wrong(state: PlayerState, beat: Interactive, reason?: string): Outcome {
  const attempts = { ...state.attempts, [beat.id]: (state.attempts[beat.id] ?? 0) + 1 };
  return { state: { ...state, attempts }, result: "wrong", reason };
}

export function answer(episode: Episode, state: PlayerState, a: Answer): Outcome {
  const beat = current(state);
  if (!beat || !isQuestion(beat)) return { state, result: "ignored" };

  if (beat.kind === "decision") {
    const opt = a.type === "decide" ? beat.options[a.option] : undefined;
    if (!opt) return { state, result: "ignored" };
    const friendship = { ...state.friendship };
    for (const [who, n] of Object.entries(opt.friendship ?? {}) as [Friend, number][]) friendship[who] = (friendship[who] ?? 0) + n;
    const decided = { ...state, friendship, decisions: { ...state.decisions, [beat.id]: a.type === "decide" ? a.option : 0 } };
    return { state: moveOn(episode, decided, opt.then), result: "decided" };
  }

  if (a.type === "reveal") {
    const route = beat.kind === "free" ? beat.routes?.[0]?.then ?? [] : [];
    return { state: moveOn(episode, state, [...route, ...beat.right]), result: "revealed" };
  }

  if (beat.kind === "choice") {
    if (a.type !== "choose") return { state, result: "ignored" };
    if (a.option !== beat.answer) return wrong(state, beat);
    return { state: moveOn(episode, state, beat.right), result: "right" };
  }

  if (beat.kind === "order") {
    if (a.type !== "arrange") return { state, result: "ignored" };
    if (bare(a.words.join(" ")) !== bare(beat.words.join(" "))) return wrong(state, beat);
    return { state: moveOn(episode, state, beat.right), result: "right" };
  }

  if (a.type !== "submit") return { state, result: "ignored" };
  const check = checkFree(a.text, beat.accept);
  if (!check.ok) return wrong(state, beat, check.reason);
  const route = pickRoute(a.text, beat.routes) ?? beat.routes?.[0] ?? null;
  return { state: moveOn(episode, state, [...beat.right, ...(route?.then ?? [])]), result: "right" };
}

/** Jumps to the start of the next scene (or the end), keeping friendship and decisions. For rewatching. */
export function skipScene(episode: Episode, state: PlayerState): PlayerState {
  if (state.done) return state;
  if (state.scene + 1 >= episode.scenes.length) return { ...state, stack: [], done: true };
  const s = state.scene + 1;
  return { ...state, scene: s, stack: [{ beats: episode.scenes[s].beats, i: 0 }] };
}

/** Fraction of the episode's scenes already passed, for the progress bar. */
export function progress(episode: Episode, state: PlayerState): number {
  return state.done ? 1 : state.scene / episode.scenes.length;
}
