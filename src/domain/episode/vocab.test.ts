import { markVocab } from "./vocab";

const vocab = [
  { term: "suitcase", pt: "mala" },
  { term: "claim ticket", pt: "comprovante" },
  { term: "tag", pt: "etiqueta" },
];

describe("markVocab", () => {
  it("marks episode words and keeps the rest as plain text", () => {
    expect(markVocab("My suitcase is missing.", vocab)).toEqual([
      { text: "My " },
      { text: "suitcase", item: vocab[0] },
      { text: " is missing." },
    ]);
  });

  it("matches multi-word terms and ignores case", () => {
    const pieces = markVocab("Do you have your Claim Ticket?", vocab);
    expect(pieces[1]).toEqual({ text: "Claim Ticket", item: vocab[1] });
  });

  it("does not mark a term inside a longer word", () => {
    expect(markVocab("Stage tags vintage", vocab).filter((p) => p.item)).toEqual([]);
  });

  it("returns the whole text when there is no vocabulary", () => {
    expect(markVocab("Hello", [])).toEqual([{ text: "Hello" }]);
  });
});
