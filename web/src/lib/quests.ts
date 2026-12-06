/**
 * Quests: the quest log's types and pure rules (QuestLog.tsx). Tested in node by tests/test_quests_ui.py.
 */

export interface QuestObjective {
  /** "chapter.objective", e.g. "0.3" - unique within the quest. */
  key: string;
  kind: string;
  kind_name: string;
  id: string;
  /** Workbook and Brain Drills objectives are in one language; "" for the rest. */
  language: string;
  language_name: string;
  name: string;
  /** The tab it is played on. */
  mode: string;
  done: boolean;
}

export interface QuestChapter {
  name: string;
  blurb: string;
  objectives: QuestObjective[];
  done: number;
  total: number;
}

export interface Quest {
  id: string;
  title: string;
  goal: string;
  blurb: string;
  after: string;
  chapters: QuestChapter[];
  done: number;
  total: number;
  current_chapter: number;
  /** The first objective not done yet, or null when the quest is complete. */
  next: string | null;
}

export interface QuestLog {
  quests: Quest[];
  /** The app's language now, so Go knows when it has to switch first. */
  language: string;
}

export function percent(done: number, total: number): number {
  if (total <= 0) return 0;
  return Math.floor((done / total) * 100);
}

/** "12 of 46" / "Complete" for a chapter or a quest. */
export function countLine(done: number, total: number): string {
  return total > 0 && done >= total ? "Complete" : `${done} of ${total}`;
}

/** The objective with this key, or null. */
export function objectiveAt(q: Quest, key: string | null): QuestObjective | null {
  if (!key) return null;
  const [c, o] = key.split(".").map(Number);
  return q.chapters[c]?.objectives[o] ?? null;
}

/** Which quest to show: the one asked for if it still exists, else the first. */
export function pickQuest(quests: readonly Quest[], wanted: string | null): string | null {
  if (wanted && quests.some((q) => q.id === wanted)) return wanted;
  return quests[0]?.id ?? null;
}

/** A chapter's look: done, current or later. Nothing is locked - a later chapter can be played any time. */
export function chapterState(q: Quest, index: number): "done" | "current" | "later" {
  const ch = q.chapters[index];
  if (ch && ch.total > 0 && ch.done >= ch.total) return "done";
  return index === q.current_chapter ? "current" : index < q.current_chapter ? "done" : "later";
}

/** The Go button's words: switching language first is said out loud. */
export function goLabel(o: QuestObjective, appLanguage: string): string {
  if (o.language && o.language !== appLanguage) return `Go (switches to ${o.language_name})`;
  return "Go";
}

/** Where the objective lives, in a few words: "Workbook · JavaScript", "Web Lab". */
export function whereLine(o: QuestObjective): string {
  return o.language_name ? `${o.kind_name} · ${o.language_name}` : o.kind_name;
}
