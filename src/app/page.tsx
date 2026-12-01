import { redirect } from "next/navigation";
import { getRepo } from "@/data/getRepo";
import { ACTIVITIES } from "@/domain/activities";
import { pickBentoMood } from "@/domain/bentoMood";
import { addDays, toStudyDay } from "@/domain/day";
import { computeStreak, MIN_STUDY_SECONDS, type DayTotal } from "@/domain/streak";
import { suggestFreeActivities } from "@/domain/suggestions";
import { TodayScreen } from "@/features/today/TodayScreen";
import "@/features/home/home.css";

export const dynamic = "force-dynamic";

export default async function Home() {
  const today = toStudyDay(new Date());
  let totals: DayTotal[] = [];
  let lastDone: Record<string, string> = {};
  let offline = false;

  try {
    const repo = await getRepo();
    if (!repo) redirect("/entrar");
    [totals, lastDone] = await Promise.all([repo.getDayTotals(addDays(today, -400)), repo.getLastDoneByActivity()]);
  } catch (e) {
    if (e && typeof e === "object" && "digest" in e && String((e as { digest: unknown }).digest).startsWith("NEXT_REDIRECT")) throw e;
    // Database asleep, unreachable or failing: show the screen anyway, and leave the reason in the Vercel logs.
    console.error("[hoje] não consegui ler o progresso:", e);
    offline = true;
  }

  const streak = computeStreak(totals, today);
  const todaySeconds = totals.find((t) => t.day === today)?.seconds ?? 0;
  const lastStudyDay = [...totals].reverse().find((t) => t.seconds >= MIN_STUDY_SECONDS)?.day ?? null;

  return (
    <TodayScreen
      today={today}
      streak={{ current: streak.current, best: streak.best }}
      mood={pickBentoMood({ today, lastStudyDay, todaySeconds })}
      todaySeconds={todaySeconds}
      fixed={ACTIVITIES.filter((a) => a.part === "fixed")}
      suggestions={suggestFreeActivities({ today, lastDoneByActivity: lastDone })}
      offline={offline}
    />
  );
}
