import { fireEvent, render, screen, within } from "@testing-library/react";
import { TodayScreen } from "./TodayScreen";
import { ACTIVITIES } from "@/domain/activities";

vi.mock("next/navigation", () => ({ useRouter: () => ({ push: vi.fn() }) }));
import { toStudyDay } from "@/domain/day";

const base = {
  today: toStudyDay(new Date()), // the progress bar only adds the server total when the page's day is today
  streak: { current: 12, best: 20 },
  mood: "WELCOME" as const,
  todaySeconds: 0,
  fixed: ACTIVITIES.filter((a) => a.part === "fixed"),
  suggestions: ACTIVITIES.filter((a) => a.part === "free").slice(0, 3),
  offline: false,
};

it("greets with the streak", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getByText("Bora, bicho! Dia 12 seguido.")).toBeVisible();
});

it("greets a first day without a zero streak", () => {
  render(<TodayScreen {...base} streak={{ current: 0, best: 0 }} />);
  expect(screen.getByText("Bora, bicho! Hoje é o primeiro dia.")).toBeVisible();
});

it("shows both parts and 3 suggestions", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getByRole("heading", { name: "Pra começar" })).toBeVisible();
  expect(screen.getByRole("heading", { name: "Depois, você escolhe" })).toBeVisible();
  expect(within(screen.getByTestId("free-list")).getAllByRole("listitem")).toHaveLength(3);
});

it("marks activities that are not built yet", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getAllByText("em construção").length).toBeGreaterThanOrEqual(5);
});

it("missed-you has no guilt and no count of missed days", () => {
  render(<TodayScreen {...base} mood="MISSED_YOU" streak={{ current: 0, best: 20 }} />);
  expect(screen.getByText("Ô, que saudade! Bora retomar com calma?")).toBeVisible();
  expect(screen.queryByText(/dias? sem estudar|perdeu|quebrou|zerou/i)).toBeNull();
});

it("offline still renders with Bento's reconnect line", () => {
  render(<TodayScreen {...base} offline />);
  expect(screen.getByText(/internet meio lenta/)).toBeVisible();
});

it("shows minutes of the 60 min goal", () => {
  render(<TodayScreen {...base} todaySeconds={1500} />);
  expect(screen.getByText("hoje: 25 de 60 min")).toBeVisible();
});

it("lists every activity with its host under 'ver todas'", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getByText("ver todas as atividades")).toBeInTheDocument();
  expect(within(screen.getByTestId("all-list")).getAllByRole("listitem")).toHaveLength(ACTIVITIES.length);
});

it("opens today's episode", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getByRole("link", { name: /Episódio 1: A mala errada/ })).toHaveAttribute("href", "/episodio/1");
});

it("pointing at an activity lights its room in the station, and the studio opens the episode", () => {
  const { container } = render(<TodayScreen {...base} />);
  const station = container.querySelector("svg.station")!;
  const review = screen.getAllByRole("listitem").find((li) => li.textContent?.includes("Revisão do dia"))!;
  fireEvent.mouseEnter(review);
  expect(station).toHaveAttribute("data-hot", "review");
  fireEvent.mouseLeave(review);
  expect(station).not.toHaveAttribute("data-hot");
  expect(station.getAttribute("data-lit")?.split(" ")).toEqual(expect.arrayContaining(["episode", "review", "pattern-of-the-day"]));
  expect(screen.getByRole("link", { name: "Estúdio: abrir" })).toBeInTheDocument();
});
