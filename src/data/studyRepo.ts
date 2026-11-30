import type { DayTotal } from "@/domain/streak";

export interface StudyRepo {
  addSeconds(day: string, seconds: number): Promise<void>;
  /** Days on or after `sinceDay`, oldest first. */
  getDayTotals(sinceDay: string): Promise<DayTotal[]>;
  /** activity id → last day it was done. */
  getLastDoneByActivity(): Promise<Record<string, string>>;
}
