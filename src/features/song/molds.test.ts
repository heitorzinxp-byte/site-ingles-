import { expect, it } from "vitest";
import { findMolds } from "./molds";

it("finds the episode molds in a chorus, with the line they are in", () => {
  const found = findMolds("I wanna stay here\nCan I hold your hand\n'cause tonight is ours");
  expect(found.map((f) => f.en)).toEqual(["wanna", "Can I", "because"]);
  expect(found[1].line).toBe("Can I hold your hand");
  expect(findMolds("La la la")).toEqual([]);
});
