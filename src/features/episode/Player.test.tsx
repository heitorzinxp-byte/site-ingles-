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

it("a listen-first line keeps its text hidden until asked", async () => {
  const user = userEvent.setup();
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir episódio" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  await user.click(screen.getByRole("button", { name: "Continuar" })); // Kennedy
  await user.click(screen.getByRole("button", { name: "Continuar" })); // Bento, listen first
  expect(screen.queryByText("Easy. One problem at a time.")).not.toBeInTheDocument();
  expect(playLine).toHaveBeenLastCalledWith(1, "bento", "Easy. One problem at a time.");
  await user.click(screen.getByRole("button", { name: "Mostrar o texto" }));
  expect(screen.getByText("Easy. One problem at a time.")).toBeVisible();
});

it("the help button gives a frame and pieces that build an accepted answer", async () => {
  const user = userEvent.setup();
  localStorage.setItem("varanda:prefs", JSON.stringify({ autoplay: false }));
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir episódio" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  for (let i = 0; i < 6; i++) {
    if (screen.queryByRole("button", { name: "Mostrar o texto" })) await user.click(screen.getByRole("button", { name: "Mostrar o texto" }));
    await user.click(screen.getByRole("button", { name: "Continuar" }));
  }
  await user.click(screen.getByRole("button", { name: "Me dá uma ajuda" }));
  const box = screen.getByLabelText("Sua resposta em inglês");
  expect(box).toHaveValue("Pão de queijo is a ");
  await user.click(screen.getByRole("button", { name: "small cheese bread" }));
  await user.click(screen.getByRole("button", { name: "for breakfast" }));
  expect(box).toHaveValue("Pão de queijo is a small cheese bread for breakfast");
  await user.click(screen.getByRole("button", { name: "Enviar" }));
  expect(screen.getByText("Boa! Deu pra entender.")).toBeVisible();
  expect(screen.getByText(/Reconheci/)).toHaveTextContent("cheese, bread, breakfast");
});
