import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { EP01 } from "@/content/episodes/ep01";
import { Player } from "./Player";

const playLine = vi.fn((...args: unknown[]) => Promise.resolve(args.length ? undefined : undefined));
vi.mock("@/client/voice", () => ({
  playLine: (...args: unknown[]) => playLine(...args),
  preloadLines: () => {},
  stopVoice: () => {},
}));
vi.mock("./stage/Stage", () => ({ Stage: () => <div data-testid="stage" /> }));

beforeEach(() => {
  playLine.mockClear();
  localStorage.clear();
});

it("plays each line's voice by itself, without pressing 'Ouvir de novo'", async () => {
  const user = userEvent.setup();
  render(<Player episode={EP01} />);
  await user.click(screen.getByRole("button", { name: "Assistir episódio" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));

  expect(playLine).toHaveBeenLastCalledWith(1, "bento", "There you are, partner!");
  await user.click(screen.getByRole("button", { name: "Continuar" }));
  expect(playLine).toHaveBeenLastCalledWith(1, "kennedy", "Hey! I'm kinda panicking. My suitcase is missing.");
});

it("stays quiet when 'Som automático' is off, and 'Mais devagar' plays slowly", async () => {
  const user = userEvent.setup();
  localStorage.setItem("varanda:prefs", JSON.stringify({ autoplay: false, alwaysPt: false }));
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir episódio" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  expect(playLine).not.toHaveBeenCalled();

  await user.click(screen.getByRole("button", { name: "Mais devagar" }));
  expect(playLine).toHaveBeenCalledWith(1, "bento", "There you are, partner!", { slow: true });
});
