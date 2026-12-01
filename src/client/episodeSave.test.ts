import { loadSave, SAVE_PREFIX, totalFriendship, writeSave } from "./episodeSave";

beforeEach(() => localStorage.clear());

describe("episode save", () => {
  it("round-trips a save", () => {
    writeSave(1, { scene: 2, done: false, friendship: { kennedy: 1 }, decisions: { a: 0 } });
    expect(loadSave(1)).toEqual({ scene: 2, done: false, friendship: { kennedy: 1 }, decisions: { a: 0 } });
  });

  it("ignores missing or broken saves", () => {
    expect(loadSave(3)).toBeNull();
    localStorage.setItem(SAVE_PREFIX + 3, "{nope");
    expect(loadSave(3)).toBeNull();
  });

  it("adds friendship across episodes", () => {
    writeSave(1, { scene: 0, done: true, friendship: { kennedy: 1 }, decisions: {} });
    writeSave(2, { scene: 0, done: true, friendship: { kennedy: 1, bento: 1 }, decisions: {} });
    localStorage.setItem("other", "x");
    expect(totalFriendship()).toEqual({ kennedy: 2, bento: 1 });
  });
});
