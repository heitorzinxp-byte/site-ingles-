/** Who can speak in an episode: cast members, the brothers one by one, and voices with no art yet. */
export type Speaker =
  | "bento" | "kennedy" | "paulo" | "mario" | "gustavo" | "kai"
  | "roxanne" | "vox" | "maeve" | "juno" | "ozzie" | "lola" | "pemberton" | "static"
  | "dusty" | "worker" | "recording";

/** Characters whose friendship the season tracks. */
export type Friend = "bento" | "kennedy" | "paulo" | "mario" | "gustavo" | "kai" | "roxanne" | "vox" | "maeve" | "juno" | "ozzie" | "lola" | "pemberton" | "static";

export type PlaceId = "rodoviaria" | "balcao" | "portao13" | "varanda" | "estudio" | "sala" | "cozinha" | "biblioteca";

/**
 * A spoken line. `listen` hides the text until the next question is answered (listening test);
 * `hear` asks to listen first and shows the text only when the learner taps for it.
 */
export type Line = {
  kind: "line"; who: Speaker; mood?: string; pose?: string; en: string; pt: string; listen?: boolean; hear?: boolean;
  /** An object the line talks about, drawn in a card over the stage (see src/features/episode/props). Stays up until the scene ends or another one replaces it. */
  show?: string;
};

/**
 * The warning before a task: what the learner is about to do, in Portuguese, the mold to use
 * and one example with its translation. Every question in an episode comes right after one.
 */
export type Prep = { kind: "prep"; task: string; mold?: string; example?: { en: string; pt: string }; tip?: string };

/** Tap the English pieces in order to build a sentence. The step between recognising and writing. */
export type Order = {
  kind: "order";
  id: string;
  label: string;
  prompt: string;
  /** The sentence in Portuguese the learner is building. */
  pt: string;
  /** The pieces in the right order; they are shuffled on screen. */
  words: string[];
  /** Extra pieces that do not belong, to make the learner think (at most two). */
  extra?: string[];
  hint: string;
  right: Beat[];
};

/** Portuguese narration between lines (what happens on screen). */
export type Note = { kind: "note"; text: string };

/** Pick one option; one is right. Covers "completar", "montar frase" and "ouvido". */
export type Choice = {
  kind: "choice";
  id: string;
  label: string;
  prompt: string;
  sentence?: string;
  replay?: Line;
  /** Lines the learner can hear and read again while answering (no translation), e.g. each brother's version. */
  recall?: Line[];
  /** When the options are people, who each one is, to show their face next to the name. */
  optionWho?: Speaker[];
  options: string[];
  answer: number;
  hint: string;
  right: Beat[];
};

/** What a free answer must have to count. Lenient on purpose: no punishment, the model answer is always shown. */
export type AcceptRule = { pattern?: string; anyOf?: string[]; minWords?: number };

export type Route = { anyOf: string[]; then: Beat[] };

/** A sentence frame with blanks and English pieces to drop in, for when a free answer is too hard. */
export type Help = { frame: string; start: string; words: string[] };

/** Write an answer in English. */
export type Free = {
  kind: "free";
  id: string;
  label: string;
  prompt: string;
  ask?: Line;
  accept: AcceptRule;
  model: string;
  alternatives: string[];
  hint: string;
  help?: Help;
  /** Lines from earlier the answer depends on, shown with their audio so nothing has to be remembered. */
  recall?: Line[];
  right: Beat[];
  routes?: Route[];
};

export type DecisionOption = { text: string; friendship?: Partial<Record<Friend, number>>; then: Beat[] };

/** A story choice with no wrong answer; it changes what happens and who remembers it. */
export type Decision = { kind: "decision"; id: string; label: string; prompt: string; options: DecisionOption[] };

export type Beat = Line | Note | Prep | Choice | Order | Free | Decision;
export type Interactive = Choice | Order | Free | Decision;

export type Scene = { id: string; title: string; place: PlaceId; context: string; cast: Speaker[]; beats: Beat[] };

export type VocabItem = { term: string; pt: string; note?: string };

export type DailyQuestion = { from: Speaker; time: string; en: string; expected: string };

export type Episode = {
  number: number;
  title: string;
  kind: string;
  summary: string;
  minutes: string;
  mold: { en: string; pt: string };
  connective: { en: string; pt: string };
  vocab: VocabItem[];
  scenes: Scene[];
  achievement: string;
  review: { item: string; example: string }[];
  questions: DailyQuestion[];
  hook: string;
};

export function isInteractive(beat: Beat): beat is Interactive {
  return beat.kind === "choice" || beat.kind === "free" || beat.kind === "decision";
}
