import { pickVoice } from "./speech";

const v = (name: string, lang: string) => ({ name, lang }) as SpeechSynthesisVoice;

describe("pickVoice", () => {
  const voices = [v("A", "en-US"), v("B", "en-US"), v("C", "en-GB"), v("D", "pt-BR")];

  it("keeps a speaker on their own accent", () => {
    expect(pickVoice(voices, "en-GB", "pemberton")?.name).toBe("C");
    expect(["A", "B"]).toContain(pickVoice(voices, "en-US", "kennedy")?.name);
  });

  it("always gives the same speaker the same voice", () => {
    expect(pickVoice(voices, "en-US", "bento")).toBe(pickVoice(voices, "en-US", "bento"));
  });

  it("falls back to any English voice, and to none without English", () => {
    expect(pickVoice([v("A", "en-AU")], "en-GB", "vox")?.name).toBe("A");
    expect(pickVoice([v("D", "pt-BR")], "en-US", "kai")).toBeNull();
  });
});
