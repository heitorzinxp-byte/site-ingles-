import { describe, expect, it } from "vitest";
import { EMPTY_BOOK, answered, dueWord, grade, mark, options } from "./words";

const base = { en: "Patch,", line: "Mine has a green patch.", linePt: "A minha tem um remendo verde.", ep: 1 };
const after = (b: typeof EMPTY_BOOK, n: number) => Array.from({ length: n }).reduce<typeof EMPTY_BOOK>((x) => answered(x), b);

describe("unknown words", () => {
  it("a marked word comes back two questions later, not before", () => {
    const b = mark(EMPTY_BOOK, base);
    expect(Object.keys(b.words)).toEqual(["patch"]);
    expect(dueWord(after(b, 1))).toBeNull();
    expect(dueWord(after(b, 2))?.key).toBe("patch");
  });
  it("right answers space it out and three in a row retire it; a miss brings it back soon", () => {
    let b = after(mark(EMPTY_BOOK, base), 2);
    b = grade(b, "patch", true);
    expect(dueWord(after(b, 4))).toBeNull();
    b = after(b, 5);
    b = grade(b, "patch", false);
    expect(b.words.patch.streak).toBe(0);
    expect(dueWord(after(b, 2))?.key).toBe("patch");
    for (let i = 0; i < 3; i++) b = grade(after(b, 40), "patch", true);
    expect(b.words.patch.learned).toBe(true);
    expect(dueWord(after(b, 100))).toBeNull();
  });
  it("never checks twice in a row", () => {
    let b = mark(mark(EMPTY_BOOK, base), { ...base, en: "tag" });
    b = grade(after(b, 2), "patch", true);
    expect(dueWord(b)).toBeNull();
    expect(dueWord(after(b, 2))?.key).toBe("tag");
  });
  it("offers the right meaning among others", () => {
    const b = mark(EMPTY_BOOK, { ...base, pt: "remendo" });
    const o = options(b.words.patch, ["remendo", "prazo", "despensa", "sobras"]);
    expect(o).toContain("remendo");
    expect(new Set(o).size).toBe(o.length);
  });
});
