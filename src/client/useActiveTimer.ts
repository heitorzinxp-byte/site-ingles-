"use client";

import { useEffect, useRef, useState } from "react";
import { tick, type ActiveState, type Earned } from "@/domain/activeTime";
import { MAX_SECONDS_PER_ENTRY } from "@/data/studyBody";

const KEY = "pending-study";
const FLUSH_MS = 30_000;

function readQueue(): Earned[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(v) ? v : [];
  } catch {
    return [];
  }
}

function writeQueue(q: Earned[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(q));
  } catch {
    /* storage blocked: the in-memory queue still works for this tab */
  }
}

function merge(q: Earned[], add: Earned[]): Earned[] {
  const m = new Map(q.map((e) => [e.day, e.seconds]));
  for (const e of add) m.set(e.day, (m.get(e.day) ?? 0) + e.seconds);
  return [...m.entries()].map(([day, seconds]) => ({ day, seconds }));
}

/** Splits big per-day totals into entries the server accepts (≤ 300s each). */
function toEntries(q: Earned[]): Earned[] {
  return q.flatMap(({ day, seconds }) => {
    const out: Earned[] = [];
    for (let left = seconds; left > 0; left -= MAX_SECONDS_PER_ENTRY) out.push({ day, seconds: Math.min(left, MAX_SECONDS_PER_ENTRY) });
    return out;
  });
}

/**
 * Counts real study time on this page and sends it to /api/study.
 * Unsent seconds survive in localStorage and are retried.
 */
export function useActiveTimer(): { todaySecondsPending: number } {
  const [pending, setPending] = useState(0);
  const state = useRef<ActiveState | null>(null);
  const queue = useRef<Earned[]>([]);
  const sending = useRef(false);

  useEffect(() => {
    const now = Date.now();
    state.current = { lastTick: now, lastInteraction: now, visible: document.visibilityState === "visible" };
    queue.current = readQueue();

    const total = () => queue.current.reduce((s, e) => s + e.seconds, 0);

    const doTick = () => {
      if (!state.current) return;
      const r = tick(state.current, Date.now());
      state.current = r.state;
      if (r.earned.length) {
        queue.current = merge(queue.current, r.earned);
        writeQueue(queue.current);
        setPending(total());
      }
    };

    const flush = async (beacon = false) => {
      doTick();
      if (sending.current || queue.current.length === 0) return;
      const sent = queue.current;
      const body = JSON.stringify({ entries: toEntries(sent) });
      if (beacon && typeof navigator.sendBeacon === "function") {
        if (navigator.sendBeacon("/api/study", new Blob([body], { type: "application/json" }))) {
          queue.current = [];
          writeQueue([]);
          setPending(0);
        }
        return;
      }
      sending.current = true;
      try {
        const res = await fetch("/api/study", { method: "POST", headers: { "content-type": "application/json" }, body });
        if (res.status === 204) {
          // keep anything earned while the request was in flight
          const sentTotals = new Map(sent.map((e) => [e.day, e.seconds]));
          queue.current = queue.current
            .map((e) => ({ day: e.day, seconds: e.seconds - (sentTotals.get(e.day) ?? 0) }))
            .filter((e) => e.seconds > 0);
          writeQueue(queue.current);
          setPending(total());
        }
      } catch {
        /* offline or server asleep: keep the queue and try again later */
      } finally {
        sending.current = false;
      }
    };

    const onInteract = () => {
      if (state.current) state.current = { ...state.current, lastInteraction: Date.now() };
    };
    const onVisibility = () => {
      doTick();
      const visible = document.visibilityState === "visible";
      if (state.current) state.current = { ...state.current, visible, lastTick: Date.now(), ...(visible ? { lastInteraction: Date.now() } : {}) };
      if (!visible) void flush(true);
    };

    const events = ["pointerdown", "keydown", "scroll", "play"] as const;
    events.forEach((e) => window.addEventListener(e, onInteract, { passive: true, capture: true }));
    document.addEventListener("visibilitychange", onVisibility);
    const t = setInterval(doTick, 1000);
    const f = setInterval(() => void flush(), FLUSH_MS);

    return () => {
      events.forEach((e) => window.removeEventListener(e, onInteract, { capture: true }));
      document.removeEventListener("visibilitychange", onVisibility);
      clearInterval(t);
      clearInterval(f);
    };
  }, []);

  return { todaySecondsPending: pending };
}
