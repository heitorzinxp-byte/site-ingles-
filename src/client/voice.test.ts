import { audioUrl, lineKey } from "./voice";

describe("lineKey", () => {
  it("matches the key the audio cutter writes (scripts/split_lines.py)", () => {
    expect(lineKey("bento", "There you are, partner!")).toBe("bento-689566b5");
  });

  it("differs by speaker and by text, and handles accents", () => {
    expect(lineKey("kai", "a")).not.toBe(lineKey("bento", "a"));
    expect(lineKey("kennedy", "pão de queijo")).toMatch(/^kennedy-[0-9a-f]{8}$/);
  });
});

it("builds the episode audio path", () => {
  expect(audioUrl(1, "bento", "There you are, partner!")).toBe("/audio/ep01/bento-689566b5.mp3");
});
