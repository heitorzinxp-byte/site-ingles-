import type { DayTotal } from "@/domain/streak";
import type { StudyEntry } from "./studyBody";

export interface StudyRepo {
  /** Adds a batch of study time once: a batch id seen before changes nothing. Atomic. */
  addBatch(batchId: string, entries: StudyEntry[]): Promise<"applied" | "duplicate">;
  /** Days on or after `sinceDay`, oldest first. */
  getDayTotals(sinceDay: string): Promise<DayTotal[]>;
  /** activity id → last day it was done. */
  getLastDoneByActivity(): Promise<Record<string, string>>;
}
