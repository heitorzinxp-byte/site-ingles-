"use client";
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { EMPTY_BOOK, type Word, type WordBook, answered, grade, mark, unmark } from "@/domain/words";

/** Words a learner taps in a line can open the drawn object they name. */
export const WORD_PROPS: Record<string, string> = {
  suitcase: "suitcase", suitcases: "suitcase", bag: "suitcase", bags: "suitcase", luggage: "suitcase", patch: "suitcase", handle: "suitcase", tag: "suitcase",
  ticket: "claim-ticket", claim: "claim-ticket",
  microphone: "microphone", mic: "microphone", cable: "microphone", cables: "microphone",
  key: "old-key", keychain: "old-key", symbol: "old-key", emblem: "old-key",
  recording: "tape-recorder", recorder: "tape-recorder",
  skillet: "skillet", pan: "skillet",
  tomatoes: "inventory", oil: "inventory", rice: "inventory", eggs: "inventory", pantry: "inventory", inventory: "inventory",
  pf: "pf", plate: "pf", meal: "pf", lunch: "pf",
  cheese: "pao-de-queijo", queijo: "pao-de-queijo",
  coffee: "cafezinho", cafezinho: "cafezinho",
  bench: "bench", cart: "cart", oven: "oven",
  map: "old-map", catalog: "old-map", shelf: "old-map", note: "old-map", door: "service-door", card: "service-door", access: "service-door",
};

const KEY = "varanda:palavras";
type Ctx = {
  book: WordBook;
  isMarked: (en: string) => boolean;
  toggle: (w: Omit<Word, "key" | "ef" | "gap" | "due" | "streak" | "learned" | "added">) => void;
  answer: () => void;
  check: (key: string, ok: boolean) => void;
  showProp: (id: string) => void;
};
const WordsCtx = createContext<Ctx | null>(null);
export const useWords = () => useContext(WordsCtx);

export const WordsProvider = WordsCtx.Provider;

/** The learner's word book, saved in this browser, with the actions the episode screens need. */
export function useWordBook(onProp: (id: string) => void): Ctx {
  const [book, setBook] = useState<WordBook>(EMPTY_BOOK);
  useEffect(() => {
    try {
      setBook({ ...EMPTY_BOOK, ...JSON.parse(localStorage.getItem(KEY) ?? "{}") });
    } catch {
      /* starts empty */
    }
  }, []);
  const save = useCallback((f: (b: WordBook) => WordBook) => {
    setBook((b) => {
      const n = f(b);
      try {
        localStorage.setItem(KEY, JSON.stringify(n));
      } catch {
        /* fine without it */
      }
      return n;
    });
  }, []);
  const value = useMemo<Ctx>(
    () => ({
      book,
      isMarked: (en) => Boolean(book.words[en.toLowerCase().replace(/[^a-z0-9'-]/g, "")]),
      toggle: (w) => save((b) => (b.words[w.en.toLowerCase().replace(/[^a-z0-9'-]/g, "")] ? unmark(b, w.en) : mark(b, w))),
      answer: () => save(answered),
      check: (key, ok) => save((b) => grade(b, key, ok)),
      showProp: onProp,
    }),
    [book, save, onProp],
  );
  return value;
}
