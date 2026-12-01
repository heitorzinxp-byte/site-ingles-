import { render, screen } from "@testing-library/react";
import { TodayScreen } from "./TodayScreen";
import { ACTIVITIES } from "@/domain/activities";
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
  expect(screen.getByText("PRA COMEÇAR (o Bento escolheu)")).toBeVisible();
  expect(screen.getByText("DEPOIS, VOCÊ ESCOLHE")).toBeVisible();
  expect(screen.getAllByTestId("free-activity")).toHaveLength(3);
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
  expect(screen.getAllByTestId("all-activity")).toHaveLength(ACTIVITIES.length);
});

it("opens today's episode", () => {
  render(<TodayScreen {...base} />);
  expect(screen.getByRole("link", { name: /Episódio 1: A mala errada/ })).toHaveAttribute("href", "/episodio/1");
});
