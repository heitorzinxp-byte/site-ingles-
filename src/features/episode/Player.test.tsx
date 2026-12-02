import { render, screen, within } from "@testing-library/react";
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
  await user.click(screen.getByRole("button", { name: "Só mostrar o texto" }));
  expect(screen.getByText("Easy. One problem at a time.")).toBeVisible();
});

it("on a listen-first line the learner can type what they heard and see what they caught", async () => {
  const user = userEvent.setup();
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir episódio" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  await user.click(screen.getByRole("button", { name: "Continuar" }));
  await user.click(screen.getByRole("button", { name: "Continuar" }));
  await user.type(screen.getByLabelText("Ouça e escreva o que você entendeu:"), "easy one problem");
  await user.click(screen.getByRole("button", { name: "Conferir" }));
  expect(screen.getByText("Você pegou 3 de 6 palavras. As sublinhadas escaparam.")).toBeVisible();
  expect(screen.getByRole("button", { name: "Ver tradução" })).toBeVisible();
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

it("while choosing the right brother, each brother's line can be read and heard again, without translation", async () => {
  const user = userEvent.setup();
  localStorage.setItem("varanda:prefs", JSON.stringify({ autoplay: false }));
  localStorage.setItem("varanda:episodio:1", JSON.stringify({ scene: 2, done: false, friendship: {}, decisions: {} }));
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Continuar da cena 3" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  while (!screen.queryByText("Relembre o que cada um disse")) await user.click(screen.getByRole("button", { name: "Continuar" }));

  expect(screen.getByText("I saw the suitcase beside the yellow bench.")).toBeVisible();
  expect(screen.getByText("No! It was behind the red sign. I remember the dramatic scene.")).toBeVisible();
  expect(screen.getByText("It was beside the blue cart at gate thirteen.")).toBeVisible();
  expect(screen.queryByText("Vi a mala ao lado do banco amarelo.")).not.toBeInTheDocument();

  await user.click(screen.getByRole("button", { name: "Ouvir Mario de novo" }));
  expect(playLine).toHaveBeenLastCalledWith(1, "mario", "No! It was behind the red sign. I remember the dramatic scene.");

  const options = within(screen.getByRole("group", { name: "Opções" })).getAllByRole("button");
  expect(options.map((o) => o.textContent)).toEqual(["Paulo", "Mario", "Gustavo"]);
  expect(options.every((o) => o.querySelector("img.face"))).toBe(true);
});

it("a finished episode can be rewatched with skips, and the first run's save is kept", async () => {
  const user = userEvent.setup();
  const first = { scene: 6, done: true, friendship: { kennedy: 1 }, decisions: { "quem-ajudar": 0 } };
  localStorage.setItem("varanda:prefs", JSON.stringify({ autoplay: false }));
  localStorage.setItem("varanda:episodio:1", JSON.stringify(first));
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir de novo" }));
  await user.click(screen.getByRole("button", { name: "Começar a cena" }));
  await user.click(screen.getByRole("button", { name: "Pular cena" }));
  expect(screen.getByText("O comprovante", { selector: ".scene-card__title" })).toBeVisible();
  expect(JSON.parse(localStorage.getItem("varanda:episodio:1")!)).toEqual(first);
});

it("a first viewing has no skip button", async () => {
  const user = userEvent.setup();
  render(<Player episode={EP01} />);
  await user.click(await screen.findByRole("button", { name: "Assistir episódio" }));
  expect(screen.queryByRole("button", { name: "Pular cena" })).not.toBeInTheDocument();
});
