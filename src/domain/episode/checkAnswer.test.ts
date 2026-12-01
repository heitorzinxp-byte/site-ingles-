import { checkFree, looksPortuguese, pickRoute } from "./checkAnswer";

describe("checkFree", () => {
  const needTo = { pattern: "\\bi need to [a-z]+" };

  it("accepts 'I need to' followed by a verb, in any case", () => {
    expect(checkFree("I need to check the tag.", needTo)).toEqual({ ok: true });
    expect(checkFree("  i NEED to compare the number ", needTo)).toEqual({ ok: true });
  });

  it("rejects a missing 'to' with the pattern reason", () => {
    expect(checkFree("I need check the tag", needTo)).toEqual({ ok: false, reason: "pattern" });
  });

  it("rejects an empty answer", () => {
    expect(checkFree("   ", needTo)).toEqual({ ok: false, reason: "empty" });
  });

  it("notices an answer written in Portuguese", () => {
    expect(checkFree("É um pão com queijo que eu como", { anyOf: ["cheese"] })).toEqual({ ok: false, reason: "portuguese" });
  });

  it("accepts when any keyword appears, also as part of a longer word", () => {
    const rule = { anyOf: ["cheese", "snack", "breakfast", "bread"] };
    expect(checkFree("It's a Brazilian cheese bread.", rule)).toEqual({ ok: true });
    expect(checkFree("People eat it for breakfast", rule)).toEqual({ ok: true });
    expect(checkFree("It is very good", rule)).toEqual({ ok: false, reason: "keywords" });
  });

  it("asks for a few words when minWords is set", () => {
    expect(checkFree("Yes", { minWords: 3 })).toEqual({ ok: false, reason: "short" });
  });
});

describe("looksPortuguese", () => {
  it("does not flag English that borrows a Portuguese name", () => {
    expect(looksPortuguese("Pão de queijo is a small cheese bread")).toBe(false);
  });
});

describe("pickRoute", () => {
  const routes = [
    { anyOf: ["tag", "number"], then: [] },
    { anyOf: ["patch", "green"], then: [] },
  ];

  it("picks the first route whose keyword is in the answer", () => {
    expect(pickRoute("I need to check the green patch", routes)).toBe(routes[1]);
    expect(pickRoute("I need to compare the number", routes)).toBe(routes[0]);
  });

  it("returns null when nothing matches", () => {
    expect(pickRoute("I need to run", routes)).toBeNull();
  });
});
