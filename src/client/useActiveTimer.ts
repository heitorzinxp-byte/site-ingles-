"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { tick, type ActiveState, type Earned } from "@/domain/activeTime";
import { MAX_SECONDS_PER_ENTRY, type StudyBatch } from "@/data/studyBody";

export const STORAGE_PREFIX = "pending-study:";
const FLUSH_MS = 30_000;
/** A tab that has not written its heartbeat for this long is gone; its unsent time is adopted. */
const STALE_MS = 120_000;

type TabStore = { heartbeat: number; open: Earned[]; outbox: StudyBatch[] };

function uuid(): string {
  const c = globalThis.crypto;
  if (c && typeof c.randomUUID === "function") return c.randomUUID();
  return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (ch) => {
    const r = (Math.random() * 16) | 0;
    return (ch === "x" ? r : (r & 0x3) | 0x8).toString(16);
  });
}

function read(key: string): TabStore | null {
  try {
    const v = JSON.parse(localStorage.getItem(key) ?? "null");
    return v && Array.isArray(v.open) && Array.isArray(v.outbox) ? v : null;
  } catch {
    return null;
  }
}

function write(key: string, s: TabStore) {
  try {
    localStorage.setItem(key, JSON.stringify(s));
  } catch {
    /* storage blocked: the in-memory copy still works for this tab */
  }
}

function otherKeys(mine: string): string[] {
  try {
    return Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX) && k !== mine);
  } catch {
    return [];
  }
}

function merge(q: Earned[], add: Earned[]): Earned[] {
  const m = new Map(q.map((e) => [e.day, e.seconds]));
  for (const e of add) m.set(e.day, (m.get(e.day) ?? 0) + e.seconds);
  return [...m.entries()].map(([day, seconds]) => ({ day, seconds }));
}

/** Seals unsent seconds into a batch with an id; the server ignores a batch id it has seen. */
function seal(open: Earned[]): StudyBatch | null {
  const entries = open.flatMap(({ day, seconds }) => {
    const out: Earned[] = [];
    for (let left = seconds; left > 0; left -= MAX_SECONDS_PER_ENTRY) out.push({ day, seconds: Math.min(left, MAX_SECONDS_PER_ENTRY) });
    return out;
  });
  return entries.length ? { id: uuid(), entries } : null;
}

/**
 * Counts real study time on this page and sends it to /api/study in batches.
 * Each tab keeps its own queue; anything unconfirmed stays queued and is resent with the
 * same batch id, so a retry can never count twice.
 */
export function useActiveTimer(): { earnedToday: (day: string) => number } {
  const [, setVersion] = useState(0);
  const earned = useRef(new Map<string, number>());

  useEffect(() => {
    const key = STORAGE_PREFIX + uuid();
    const now = Date.now();
    let state: ActiveState = { lastTick: now, lastInteraction: now, visible: document.visibilityState === "visible" };
    const store: TabStore = { heartbeat: now, open: [], outbox: [] };
    let sending = false;

    const save = () => {
      store.heartbeat = Date.now();
      write(key, store);
    };

    const doTick = () => {
      const r = tick(state, Date.now());
      state = r.state;
      if (r.earned.length) {
        store.open = merge(store.open, r.earned);
        for (const e of r.earned) earned.current.set(e.day, (earned.current.get(e.day) ?? 0) + e.seconds);
        setVersion((v) => v + 1);
      }
      save();
    };

    const adoptClosedTabs = () => {
      for (const k of otherKeys(key)) {
        const other = read(k);
        if (!other) continue;
        if (Date.now() - other.heartbeat < STALE_MS) continue; // still open: leave it alone
        // Seal its loose seconds in its own store first, so a crash here can only resend
        // batches that already have an id (harmless), never re-count loose seconds.
        const sealed = seal(other.open);
        if (sealed) {
          other.open = [];
          other.outbox.push(sealed);
          write(k, other);
        }
        const known = new Set(store.outbox.map((b) => b.id));
        store.outbox.push(...other.outbox.filter((b) => !known.has(b.id)));
        save();
        try {
          localStorage.removeItem(k);
        } catch {
          /* ignore */
        }
      }
    };

    const flush = async (keepalive = false) => {
      doTick();
      const sealed = seal(store.open);
      if (sealed) {
        store.open = [];
        store.outbox.push(sealed);
      }
      adoptClosedTabs();
      save();
      if (sending || store.outbox.length === 0) return;

      const batches = [...store.outbox];
      sending = true;
      try {
        const res = await fetch("/api/study", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ batches }),
          keepalive,
        });
        if (res.status === 204) {
          const sent = new Set(batches.map((b) => b.id));
          store.outbox = store.outbox.filter((b) => !sent.has(b.id));
          save();
        }
      } catch {
        /* offline or server asleep: keep everything and try again later */
      } finally {
        sending = false;
      }
    };

    const onInteract = () => {
      state = { ...state, lastInteraction: Date.now() };
    };
    const onVisibility = () => {
      doTick();
      const visible = document.visibilityState === "visible";
      const t = Date.now();
      state = { ...state, visible, lastTick: t, ...(visible ? { lastInteraction: t } : {}) };
      if (!visible) void flush(true);
    };

    const events = ["pointerdown", "keydown", "scroll", "play"] as const;
    events.forEach((e) => window.addEventListener(e, onInteract, { passive: true, capture: true }));
    document.addEventListener("visibilitychange", onVisibility);
    save();
    const t = setInterval(doTick, 1000);
    const f = setInterval(() => void flush(), FLUSH_MS);

    return () => {
      events.forEach((e) => window.removeEventListener(e, onInteract, { capture: true }));
      document.removeEventListener("visibilitychange", onVisibility);
      clearInterval(t);
      clearInterval(f);
    };
  }, []);

  const earnedToday = useCallback((day: string) => earned.current.get(day) ?? 0, []);
  return { earnedToday };
}
