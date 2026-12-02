import { answer, current, next, progress, skipScene, start } from "./engine";
import type { Beat, Episode, Line } from "./types";

const line = (en: string): Line => ({ kind: "line", who: "bento", en, pt: en });

function ep(scenes: Beat[][]): Episode {
  return {
    number: 99, title: "t", kind: "k", summary: "", minutes: "", mold: { en: "", pt: "" }, connective: { en: "", pt: "" },
    vocab: [], achievement: "", review: [], questions: [], hook: "",
    scenes: scenes.map((beats, i) => ({ id: `s${i}`, title: `S${i}`, place: "varanda", context: "", cast: ["bento"], beats })),
  };
}

const choice: Beat = { kind: "choice", id: "c", label: "", prompt: "", options: ["to", "for"], answer: 0, hint: "h", right: [line("yay")] };
const free: Beat = {
  kind: "free", id: "f", label: "", prompt: "", accept: { pattern: "i need to" }, model: "", alternatives: [], hint: "",
  right: [line("nice")],
  routes: [{ anyOf: ["tag"], then: [line("gustavo checks")] }, { anyOf: ["patch"], then: [line("paulo looks")] }],
};
const decision: Beat = {
  kind: "decision", id: "d", label: "", prompt: "",
  options: [
    { text: "A", friendship: { kennedy: 1 }, then: [line("kennedy path")] },
    { text: "B", friendship: { bento: 1 }, then: [line("bento path")] },
  ],
};

const en = (b: Beat | null) => (b && b.kind === "line" ? b.en : b?.kind);

describe("episode engine", () => {
  it("walks lines and moves into the next scene", () => {
    const e = ep([[line("a"), line("b")], [line("c")]]);
    let s = start(e);
    expect(en(current(s))).toBe("a");
    s = next(e, s);
    expect(en(current(s))).toBe("b");
    s = next(e, s);
    expect(s.scene).toBe(1);
    expect(en(current(s))).toBe("c");
    s = next(e, s);
    expect(s.done).toBe(true);
    expect(current(s)).toBeNull();
    expect(progress(e, s)).toBe(1);
  });

  it("does not skip a question with next()", () => {
    const e = ep([[choice, line("after")]]);
    const s = start(e);
    expect(next(e, s)).toBe(s);
  });

  it("counts wrong tries and stays on the question", () => {
    const e = ep([[choice, line("after")]]);
    const out = answer(e, start(e), { type: "choose", option: 1 });
    expect(out.result).toBe("wrong");
    expect(out.state.attempts.c).toBe(1);
    expect(current(out.state)?.kind).toBe("choice");
  });

  it("plays the reaction, then continues where the scene was", () => {
    const e = ep([[choice, line("after")]]);
    const out = answer(e, start(e), { type: "choose", option: 0 });
    let state = out.state;
    expect(out.result).toBe("right");
    expect(en(current(state))).toBe("yay");
    state = next(e, state);
    expect(en(current(state))).toBe("after");
  });

  it("word tiles: a wrong order counts a try, the right order plays the reaction", () => {
    const order: Beat = { kind: "order", id: "o", label: "", prompt: "", pt: "", words: ["I need to", "go."], hint: "h", right: [line("yay")] };
    const e = ep([[order, line("after")]]);
    const bad = answer(e, start(e), { type: "arrange", words: ["go.", "I need to"] });
    expect(bad.result).toBe("wrong");
    expect(bad.state.attempts.o).toBe(1);
    const good = answer(e, bad.state, { type: "arrange", words: ["I need to", "go."] });
    expect(good.result).toBe("right");
    expect(en(current(good.state))).toBe("yay");
  });

  it("a prep card is passed with next() like a line", () => {
    const e = ep([[{ kind: "prep", task: "t" }, line("after")]]);
    expect(en(current(next(e, start(e))))).toBe("after");
  });

  it("reveal moves on without a right answer", () => {
    const e = ep([[choice, line("after")]]);
    const out = answer(e, start(e), { type: "reveal" });
    expect(out.result).toBe("revealed");
    expect(en(current(out.state))).toBe("yay");
  });

  it("routes a free answer by its keywords, after the reaction", () => {
    const e = ep([[free, line("end")]]);
    let { state } = answer(e, start(e), { type: "submit", text: "I need to look at the green patch" });
    expect(en(current(state))).toBe("nice");
    state = next(e, state);
    expect(en(current(state))).toBe("paulo looks");
    state = next(e, state);
    expect(en(current(state))).toBe("end");
  });

  it("uses the first route when the answer matches none", () => {
    const e = ep([[free]]);
    let { state } = answer(e, start(e), { type: "submit", text: "I need to go" });
    state = next(e, state);
    expect(en(current(state))).toBe("gustavo checks");
  });

  it("rejects a free answer that breaks the rule and says why", () => {
    const e = ep([[free]]);
    const out = answer(e, start(e), { type: "submit", text: "I need check" });
    expect(out).toMatchObject({ result: "wrong", reason: "pattern" });
  });

  it("a decision adds friendship, is remembered, and plays its path", () => {
    const e = ep([[decision, line("end")]]);
    const { state, result } = answer(e, start(e), { type: "decide", option: 1 });
    expect(result).toBe("decided");
    expect(state.friendship).toEqual({ bento: 1 });
    expect(state.decisions).toEqual({ d: 1 });
    expect(en(current(state))).toBe("bento path");
  });

  it("can start from a later scene to resume", () => {
    const e = ep([[line("a")], [line("b")]]);
    expect(en(current(start(e, 1)))).toBe("b");
    expect(en(current(start(e, 7)))).toBe("b");
  });

  it("skipScene jumps to the next scene's first beat and keeps friendship, then ends", () => {
    const e = ep([[decision, line("a")], [line("b")]]);
    const decided = answer(e, start(e), { type: "decide", option: 0 }).state;
    const s = skipScene(e, decided);
    expect(s.scene).toBe(1);
    expect(en(current(s))).toBe("b");
    expect(s.friendship).toEqual({ kennedy: 1 });
    expect(skipScene(e, s).done).toBe(true);
  });
});
