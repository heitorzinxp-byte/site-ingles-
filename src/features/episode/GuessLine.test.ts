import { describe, expect, it } from "vitest";
import { scoreGuess } from "./GuessLine";

describe("scoreGuess", () => {
  it("counts the words of the line the learner caught, ignoring case and punctuation", () => {
    const r = scoreGuess("its a cafezinho", "It's a cafezinho, partner.");
    expect(r.hit).toBe(2);
    expect(r.total).toBe(4);
    expect(r.marks.map((m) => m.ok)).toEqual([false, true, true, false]);
  });
  it("a full guess in any case is perfect", () => {
    expect(scoreGuess("i heard that dusty", "I heard that, Dusty.")).toMatchObject({ hit: 4, total: 4 });
  });
});
