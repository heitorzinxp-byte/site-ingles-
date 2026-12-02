import { expect, test, type Page } from "@playwright/test";
import { EP01 } from "../src/content/episodes/ep01";
import type { Beat } from "../src/domain/episode/types";

/** Answers for every question in episode 1, keyed by the prompt shown on screen. */
function answers(beats: Beat[], out = new Map<string, Beat>()) {
  for (const b of beats) {
    if (b.kind === "choice" || b.kind === "free" || b.kind === "decision" || b.kind === "order") out.set(b.prompt + (b.kind === "order" ? b.pt : ""), b);
    if (b.kind === "choice" || b.kind === "free" || b.kind === "order") answers(b.right, out);
    if (b.kind === "free") for (const r of b.routes ?? []) answers(r.then, out);
    if (b.kind === "decision") for (const o of b.options) answers(o.then, out);
  }
  return out;
}
const BY_PROMPT = answers(EP01.scenes.flatMap((s) => s.beats));

async function step(page: Page): Promise<"end" | "more"> {
  const end = page.getByText(`Fim do episódio ${EP01.number}`);
  const startScene = page.getByRole("button", { name: "Começar a cena" });
  const cont = page.getByRole("button", { name: "Continuar", exact: true });
  const ask = page.locator("#ask-title");
  const prep = page.getByRole("button", { name: "Entendi, vamos lá" });
  await expect(end.or(startScene).or(cont).or(prep).or(ask).first()).toBeVisible();

  if (await end.isVisible()) return "end";
  if (await startScene.isVisible()) return startScene.click().then(() => "more" as const);
  if (await cont.isVisible()) return cont.click().then(() => "more" as const);
  if (await prep.isVisible()) return prep.click().then(() => "more" as const);

  const orderPt = page.locator(".order__pt");
  const key = ((await ask.textContent()) ?? "") + ((await orderPt.count()) ? ((await orderPt.textContent()) ?? "").replace(/[“”]/g, "") : "");
  const beat = BY_PROMPT.get(key);
  expect(beat, "question from the script").toBeDefined();
  if (beat!.kind === "decision") await page.getByRole("button", { name: beat!.options[0].text }).click();
  if (beat!.kind === "choice") await page.getByRole("group", { name: "Opções" }).getByRole("button", { name: beat!.options[beat!.answer], exact: true }).click();
  if (beat!.kind === "order") {
    const pieces = page.getByRole("group", { name: "Peças em inglês" });
    for (const w of beat!.words) await pieces.getByRole("button", { name: w, exact: true }).click();
    await page.getByRole("button", { name: "Conferir" }).click();
  }
  if (beat!.kind === "free") {
    await page.getByLabel("Sua resposta em inglês").fill(beat!.model);
    await page.getByRole("button", { name: "Enviar" }).click();
  }
  return "more";
}

test("plays episode 1 from the first scene to the end and saves friendship", async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/episodio/1");
  await page.getByRole("button", { name: "Assistir episódio" }).click();

  for (let i = 0; i < 200; i++) if ((await step(page)) === "end") break;

  await expect(page.getByRole("heading", { name: "A mala errada" })).toBeVisible();
  await expect(page.getByText("+1 de amizade")).toBeVisible();
  await expect(page.getByText("claim ticket").first()).toBeVisible();

  const saved = await page.evaluate(() => localStorage.getItem("varanda:episodio:1"));
  expect(JSON.parse(saved!)).toMatchObject({ done: true, friendship: { kennedy: 1 } });
});

test("a wrong pick gets Bento's hint and the right answer still moves on", async ({ page }) => {
  await page.goto("/episodio/1");
  await page.evaluate(() => localStorage.setItem("varanda:episodio:1", JSON.stringify({ scene: 1, done: false, friendship: {}, decisions: {} })));
  await page.reload();
  await page.getByRole("button", { name: "Continuar da cena 2" }).click();
  await page.getByRole("button", { name: "Começar a cena" }).click();
  for (let i = 0; i < 10; i++) await page.getByRole("button", { name: "Continuar", exact: true }).click();
  await page.getByRole("button", { name: "Entendi, vamos lá" }).click();

  await page.getByRole("button", { name: "for", exact: true }).click();
  await expect(page.getByText(/a gente coloca uma pecinha: 'to'/)).toBeVisible();
  await page.getByRole("button", { name: "to", exact: true }).click();
  await expect(page.getByText("I need to show my claim ticket.")).toBeVisible();
});
