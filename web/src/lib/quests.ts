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
  /** 0-3: a check per third of a Workbook page or Concepts topic, per good Brain Drills round (no misses, or misses fixed; the third needs a perfect one) or pass, all three for a flag. */
  checks: number;
  /** All three checks. */
  done: boolean;
  /** Workbook only: exercises solved on the page, and how many it has. */
  solved?: number;
  of?: number;
  /** History only: the day it was last played ("" when the mode keeps no date). */
  last?: string;
}

export interface QuestChapter {
  name: string;
  blurb: string;
  objectives: QuestObjective[];
  done: number;
  total: number;
  checks: number;
  max_checks: number;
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
  /** The first objective with no check yet (then the first short of three), or null when the quest is complete. */
  next: string | null;
  checks: number;
  max_checks: number;
}

export interface QuestLog {
  quests: Quest[];
  /** The app's language now, so Go knows when it has to switch first. */
  language: string;
}

/** What has been played, grouped like the quest log (GET /api/quests/history). */
export interface HistoryGroup {
  /** The quest's id; "" for Elsewhere. */
  id: string;
  title: string;
  chapters: { name: string; objectives: QuestObjective[] }[];
}

export interface QuestHistory {
  groups: HistoryGroup[];
  max_checks: number;
  language: string;
}

export const MAX_CHECKS = 3;

/** The three marks, earned first: [true, true, false] for two checks. */
export function checkMarks(checks: number, max = MAX_CHECKS): boolean[] {
  return Array.from({ length: max }, (_, i) => i < checks);
}

/** The thirds a page or topic of n things checks at: ceil(n/3), ceil(2n/3), n (the server's rule). */
export function thresholds(n: number, max = MAX_CHECKS): number[] {
  if (n <= 0) return [];
  return Array.from({ length: max }, (_, i) => Math.ceil((n * (i + 1)) / max));
}

/** How many checks `solved` of `n` things has earned: the thresholds it has reached (0-3). */
export function checksAt(solved: number, n: number, max = MAX_CHECKS): number {
  return thresholds(n, max).filter((t) => solved >= t).length;
}

/** A check just earned somewhere in the app, as the corner notice shows it. */
export interface CheckEarned {
  /** kind:language:id - the same objective in two quests is one notice. */
  key: string;
  checks: number;
  /** "Check 2 of 3 earned" / "All 3 checks earned". */
  title: string;
  /** What it was for: "Printing · Workbook · Python". */
  what: string;
  /** The quest it counts toward, plus the Workbook's next step: "Python basics - 14 of 20 solved, next check at 20". */
  detail: string;
}

function objectiveKey(o: QuestObjective): string {
  return `${o.kind}:${o.language}:${o.id}`;
}

/** Every objective's checks by `kind:language:id`, from one reading of the quest log. */
export function checksByKey(log: QuestLog): Map<string, number> {
  const out = new Map<string, number>();
  for (const q of log.quests) for (const c of q.chapters) for (const o of c.objectives) out.set(objectiveKey(o), o.checks);
  return out;
}

/** Whether going from `before` to `after` passes earned a check: only the first three do. */
export function checksGained(before: number, after: number): boolean {
  return Math.min(after, MAX_CHECKS) > Math.min(before, MAX_CHECKS);
}

/** "Check 2 of 3 earned", "Checks 1-2 of 3 earned", "All 3 checks earned". */
export function earnedTitle(before: number, after: number): string {
  if (after >= MAX_CHECKS) return `All ${MAX_CHECKS} checks earned`;
  return after - before > 1
    ? `Checks ${before + 1}-${after} of ${MAX_CHECKS} earned`
    : `Check ${after} of ${MAX_CHECKS} earned`;
}

/** What earns the next of the three marks, in words. */
export function chaseLine(checks: number, kind = ""): string {
  const got = `${Math.min(checks, MAX_CHECKS)} of ${MAX_CHECKS} checks`;
  if (checks >= MAX_CHECKS) return `All ${MAX_CHECKS} checks earned`;
  if (kind !== "brain") return `${got}. Get it right once more for the next.`;
  return checks === MAX_CHECKS - 1
    ? `${got}. The last one needs a round with no misses on the first try.`
    : `${got}. Finish a round with no misses, or fix the ones you missed, for the next.`;
}

/** Under a page or topic of n things: "3 more to your next check", "All 3 checks earned". */
export function toGoLine(solved: number, n: number): string {
  const nextAt = thresholds(n).find((t) => t > solved);
  return nextAt === undefined ? `All ${MAX_CHECKS} checks earned` : `${nextAt - solved} more to your next check`;
}

/**
 * The checks earned between two readings of the quest log, in quest-log order: every objective whose checks went up.
 * An objective missing from `before` (a new quest) earns nothing here, so adding content never fires notices.
 */
export function checksEarned(before: QuestLog, after: QuestLog): CheckEarned[] {
  const was = checksByKey(before);
  const out: CheckEarned[] = [];
  const seen = new Set<string>();
  for (const q of after.quests)
    for (const c of q.chapters)
      for (const o of c.objectives) {
        const key = objectiveKey(o);
        if (seen.has(key)) continue;
        seen.add(key);
        const old = was.get(key);
        if (old === undefined || o.checks <= old) continue;
        const title = earnedTitle(old, o.checks);
        let detail = q.title;
        if (o.kind === "workbook" && o.of !== undefined && o.solved !== undefined) {
          const nextAt = thresholds(o.of).find((t) => t > (o.solved ?? 0));
          detail += ` - ${o.solved} of ${o.of} solved` + (nextAt === undefined ? "" : `, next check at ${nextAt}`);
        }
        out.push({ key, checks: o.checks, title, what: `${o.name} · ${whereLine(o)}`, detail });
      }
  return out;
}

/** Said for screen readers and on hover: "2 of 3 checks", with the Workbook's next step when there is one. */
export function checksLine(o: QuestObjective): string {
  const base = `${o.checks} of ${MAX_CHECKS} checks`;
  if (o.kind !== "workbook" || o.of === undefined || o.solved === undefined) return base;
  const nextAt = thresholds(o.of).find((t) => t > (o.solved ?? 0));
  const solved = `${o.solved} of ${o.of} exercises solved`;
  return nextAt === undefined ? `${base} - ${solved}` : `${base} - ${solved}, next check at ${nextAt}`;
}

/** "today", "yesterday", "3 days ago", or the date; "" when the mode keeps no date. Days are YYYY-MM-DD. */
export function lastLine(day: string | undefined, today: string): string {
  if (!day) return "";
  const ms = Date.parse(`${today}T00:00:00Z`) - Date.parse(`${day}T00:00:00Z`);
  if (Number.isNaN(ms)) return day;
  const days = Math.round(ms / 86400000);
  if (days <= 0) return "today";
  if (days === 1) return "yesterday";
  if (days < 30) return `${days} days ago`;
  return day;
}

/** How many items a history group lists. */
export function groupCount(g: HistoryGroup): number {
  return g.chapters.reduce((n, c) => n + c.objectives.length, 0);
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

/**
 * The quest list in the player's own order (the user, 2026-12-17: drag quests so your priorities sit at the top).
 * `saved` is the ids in the order the player left them: those come first, in that order, skipping any quest that is
 * gone; quests the player has never placed (new ones) follow in the server's order. Nothing is lost or repeated.
 */
export function orderQuests<Q extends { id: string }>(quests: readonly Q[], saved: readonly string[] | null): Q[] {
  const byId = new Map(quests.map((q) => [q.id, q]));
  const out: Q[] = [];
  const used = new Set<string>();
  for (const id of saved ?? []) {
    const q = byId.get(id);
    if (q && !used.has(id)) {
      out.push(q);
      used.add(id);
    }
  }
  for (const q of quests) if (!used.has(q.id)) out.push(q);
  return out;
}

/** The ids after moving the one at `from` to sit at `to` (both clamped); the list is otherwise unchanged. */
export function moveQuest(ids: readonly string[], from: number, to: number): string[] {
  const out = [...ids];
  if (!out.length || from < 0 || from >= out.length) return out;
  const [it] = out.splice(from, 1);
  out.splice(Math.max(0, Math.min(to, out.length)), 0, it);
  return out;
}

/** How close to the scrolling area's top or bottom edge a drag starts scrolling it (pixels). */
export const EDGE_ZONE = 90;
/** Within this many pixels of the edge (or past it) is "all the way": top speed, which grows the longer you hold. */
export const EDGE_HARD = 12;
/** Pixels a frame: a crawl as the drag enters the zone, then `EDGE_TOP` at the edge, up to 3x that when held. */
export const EDGE_SLOW = 3;
export const EDGE_TOP = 45;

/**
 * How far to scroll the quest list this frame while a quest is dragged: negative is up, 0 is not at all.
 *
 * `y` is the pointer, `top`/`bottom` the visible edges of the scrolling area, `heldMs` how long the pointer has been
 * at the very edge. The browser's own drag scrolling is slow and stops getting faster, so a long list took ages to
 * cross: this ramps from a crawl to fast as you near the edge, and keeps speeding up (to triple, over 1.5 s) while
 * you hold it right at the edge or beyond it (over the bar above the list, say).
 */
export function edgeScrollStep(y: number, top: number, bottom: number, heldMs = 0): number {
  if (!(bottom > top)) return 0;
  const zone = Math.min(EDGE_ZONE, (bottom - top) / 3);
  const fromTop = y - top;
  const fromBottom = bottom - y;
  const dist = Math.min(fromTop, fromBottom);
  if (dist >= zone) return 0;
  const dir = fromTop < fromBottom ? -1 : 1;
  let speed: number;
  if (dist <= EDGE_HARD) {
    speed = EDGE_TOP * (1 + 2 * Math.min(Math.max(heldMs, 0), 1500) / 1500);
  } else {
    const t = 1 - (dist - EDGE_HARD) / (zone - EDGE_HARD); // 0 entering the zone, 1 at the hard edge
    speed = EDGE_SLOW + (EDGE_TOP - EDGE_SLOW) * t * t;
  }
  return dir * Math.round(speed);
}

/** Whether `ids` differs from the server's order (so "Reset order" is worth showing). */
export function isCustomOrder(ids: readonly string[], serverIds: readonly string[]): boolean {
  return ids.length !== serverIds.length || ids.some((id, i) => id !== serverIds[i]);
}
