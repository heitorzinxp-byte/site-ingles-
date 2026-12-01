import { existsSync } from "node:fs";
import { join } from "node:path";
import { audioUrl } from "@/client/voice";
import { checkFree } from "@/domain/episode/checkAnswer";
import type { Beat, Line } from "@/domain/episode/types";
import { SPEAKERS } from "../speakers";
import { EPISODES } from "./index";

function* walk(beats: Beat[]): Generator<Beat> {
  for (const b of beats) {
    yield b;
    if (b.kind === "choice") { if (b.replay) yield b.replay; yield* b.recall ?? []; yield* walk(b.right); }
    if (b.kind === "free") { if (b.ask) yield b.ask; yield* walk(b.right); for (const r of b.routes ?? []) yield* walk(r.then); }
    if (b.kind === "decision") for (const o of b.options) yield* walk(o.then);
  }
}

describe.each(EPISODES.map((e) => [e.number, e] as const))("episode %i", (_n, ep) => {
  const all = ep.scenes.flatMap((s) => [...walk(s.beats)].map((b) => ({ b, scene: s })));

  it("every pose on stage has a cut-out image", () => {
    for (const { b } of all) {
      if (b.kind !== "line") continue;
      const info = SPEAKERS[b.who];
      if (!info.art) continue;
      const file = join(process.cwd(), "public/characters", info.art, `${b.pose ?? info.defaultPose}.webp`);
      expect(existsSync(file), `${b.who}/${b.pose}`).toBe(true);
    }
  });

  it("every speaker with art is in the scene's cast", () => {
    for (const { b, scene } of all) {
      if (b.kind === "line" && SPEAKERS[(b as Line).who].art) expect(scene.cast, `${scene.id}: ${b.en}`).toContain(b.who);
    }
  });

  it("choices point at a real option and ids are unique", () => {
    const ids = new Set<string>();
    for (const { b } of all) {
      if (b.kind === "choice") expect(b.options[b.answer]).toBeDefined();
      if (b.kind === "choice" || b.kind === "free" || b.kind === "decision") {
        expect(ids.has(b.id), b.id).toBe(false);
        ids.add(b.id);
      }
    }
  });

  it("the model and alternative answers pass their own rule", () => {
    for (const { b } of all) {
      if (b.kind !== "free") continue;
      for (const answer of [b.model, ...b.alternatives]) expect(checkFree(answer, b.accept), `${b.id}: ${answer}`).toEqual({ ok: true });
    }
  });

  it("the help frame leads to an accepted answer with its first piece", () => {
    for (const { b } of all) {
      if (b.kind !== "free" || !b.help) continue;
      expect(checkFree(b.help.start + b.help.words[0], b.accept), b.id).toEqual({ ok: true });
    }
  });

  it("every line has its recorded voice", () => {
    for (const { b } of all) {
      if (b.kind !== "line") continue;
      const file = join(process.cwd(), "public", audioUrl(ep.number, b.who, b.en));
      expect(existsSync(file), `${b.who}: ${b.en}`).toBe(true);
    }
  });

  it("every new word has Bento's recorded voice for the end screen", () => {
    for (const v of ep.vocab) expect(existsSync(join(process.cwd(), "public", audioUrl(ep.number, "bento", v.term))), v.term).toBe(true);
  });

  it("every new word is said in some line", () => {
    const spoken = all.map(({ b }) => (b.kind === "line" ? b.en.toLowerCase() : "")).join(" ");
    for (const v of ep.vocab) expect(spoken, v.term).toContain(v.term.toLowerCase());
  });
});
