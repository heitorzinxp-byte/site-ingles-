import { render, screen } from "@testing-library/react";
import { CharacterArt, BENTO_POSE } from "./CharacterArt";

it("shows the approved pose image", () => {
  render(<CharacterArt id="bento" pose="welcome" size={200} />);
  expect(screen.getByRole("img", { name: "Bento" })).toHaveAttribute(
    "src",
    expect.stringContaining("/characters/bento/welcome.webp"),
  );
});

it("falls back to the character's default pose", () => {
  render(<CharacterArt id="roxanne" size={200} />);
  expect(screen.getByRole("img", { name: "Roxanne" })).toHaveAttribute(
    "src",
    expect.stringContaining("/characters/roxanne/front.webp"),
  );
});

it("shows the three brothers together", () => {
  render(<CharacterArt id="brothers" size={200} />);
  expect(screen.getByRole("img", { name: "Paulo" })).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "Mario" })).toBeInTheDocument();
  expect(screen.getByRole("img", { name: "Gustavo" })).toBeInTheDocument();
});

it("shows a silhouette with 'chegando em breve' when art is pending", () => {
  render(<CharacterArt id="dusty" size={200} />);
  expect(screen.getByText("chegando em breve")).toBeInTheDocument();
  expect(screen.getByText("Dusty")).toBeInTheDocument();
  expect(screen.queryByRole("img", { name: "Dusty" })).toBeNull();
});

it("maps every Bento mood to a pose that exists", () => {
  expect(BENTO_POSE).toEqual({ WELCOME: "welcome", MISSED_YOU: "missed-you", PROUD: "proud", CHEERING: "cheering" });
});

it("decorative art has empty alt so the card text names the host only once", () => {
  const { container } = render(<CharacterArt id="bento" size={64} decorative />);
  expect(container.querySelector("img")).toHaveAttribute("alt", "");
});

it.each(["vox", "maeve", "juno", "kai", "ozzie", "lola", "pemberton"] as const)("new cast member %s shows their front view", (id) => {
  const { container } = render(<CharacterArt id={id} size={120} />);
  expect(container.querySelector("img")).toHaveAttribute("src", `/characters/${id}/front.webp`);
});
