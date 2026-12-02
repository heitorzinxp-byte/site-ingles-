import { describe, expect, it } from "vitest";
import { type Key, classify, ease, keyTimes, kindOf, layerAt, newLayer, newProject, sample, setKey, suggestBeats } from "./model";

const k = (t: number, x: number, e: Key["ease"] = "linear"): Key => ({ t, x, y: 0, scale: 1, rot: 0, opacity: 1, ease: e });

describe("keyframes", () => {
  it("holds the first and last key outside the range and interpolates between", () => {
    const keys = [k(1, 0), k(3, 100)];
    expect(sample(keys, 0).x).toBe(0);
    expect(sample(keys, 2).x).toBe(50);
    expect(sample(keys, 9).x).toBe(100);
  });
  it("eases shape the way out of a key, and hold keeps the pose until the next key", () => {
    expect(sample([k(0, 0, "in"), k(1, 100)], 0.5).x).toBeLessThan(50);
    expect(sample([k(0, 0, "out"), k(1, 100)], 0.5).x).toBeGreaterThan(50);
    expect(sample([k(0, 0, "hold"), k(1, 100)], 0.99).x).toBe(0);
    expect(ease("inOut", 0.5)).toBeCloseTo(0.5);
  });
  it("keeps one key per frame and lists key times once", () => {
    const keys = setKey([k(0, 0), k(1, 10)], k(1.01, 99), 24);
    expect(keys).toHaveLength(2);
    expect(keys[1].x).toBe(99);
    const p = newProject("p", "B", [{ ...newLayer("a", "x", 1), keys: [k(1, 0)] }]);
    p.camera = [k(0, 0), k(1, 5)];
    expect(keyTimes(p)).toEqual([0, 1]);
  });
  it("parallax: the far background moves less than the front with the same camera move", () => {
    const back = newLayer("fundo", "a", 0);
    const front = newLayer("frente", "b", 1);
    const p = newProject("p", "B", [back, front]);
    p.camera = [k(0, 100)];
    expect(Math.abs(layerAt(p, back, 0).x)).toBeLessThan(Math.abs(layerAt(p, front, 0).x));
  });
});

describe("cutscene planning", () => {
  it("marks physical and dramatic moments for full animation and says why", () => {
    expect(classify("Kennedy pula do banco e aterrissa")).toMatchObject({ kind: "full", reasons: ["salto e aterrissagem"] });
    expect(classify("Os dois se abraçam no fim").kind).toBe("full");
    expect(classify("Bento explica o cafezinho").kind).toBe("illustrated");
  });
  it("breaks a jump into anticipation, flight, contact and settle", () => {
    const beats = suggestBeats("ele pula");
    expect(beats.map((b) => b.principles).flat()).toEqual(expect.arrayContaining(["anticipation", "squash", "follow", "arcs"]));
    expect(beats.length).toBeGreaterThanOrEqual(6);
  });
});

describe("assets", () => {
  it("sorts files by what the studio can do with them", () => {
    expect(kindOf("a.PNG")).toBe("image");
    expect(kindOf("a.svg")).toBe("svg");
    expect(kindOf("a.gif")).toBe("gif");
    expect(kindOf("cut.webm")).toBe("video");
    expect(kindOf("hero.atlas")).toBe("spine");
    expect(kindOf("notes.txt")).toBe("other");
  });
});
