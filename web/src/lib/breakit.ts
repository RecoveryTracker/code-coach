/**
 * Break it: the screen's types and pure rules (BreakIt.tsx). Tested in node by tests/test_breakit_ui.py.
 */

import type { Syntax } from "./codeColors";

export interface BreakCrack {
  state: "open" | "found" | "shown";
  /** Only once asked for. */
  hint: string;
  /** The rest only once found or shown. */
  title?: string;
  why?: string;
  kit?: string;
  /** Your smallest breaking input, in characters (0 when it was shown). */
  size?: number;
  call?: string;
  /** The smallest there is. */
  best?: number;
}

export interface BreakRound {
  id: string;
  title: string;
  language: string;
  level: number;
  name: string;
  params: string[];
  promise: string;
  send: string;
  sealed: boolean;
  /** "" while a sealed round is still sealed. */
  code: string;
  tries: number;
  cracks: BreakCrack[];
}

export interface BreakOverview {
  language: string;
  syntax?: Syntax;
  rounds: BreakRound[];
  kit: { name: string; tip: string; found: boolean }[];
}

export interface BreakTry {
  broke: boolean;
  how: "" | "wrong" | "error" | "changed" | "forever";
  got: string;
  want: string;
  call: string;
  size: number;
  /** Cracks found for the first time (their ids, for XP). */
  new: string[];
  /** Cracks broken with a smaller input than before (their titles). */
  smaller: string[];
  /** Every crack this input opened. */
  titles: string[];
  round: BreakRound;
}

export function isSmallest(c: BreakCrack): boolean {
  return c.state === "found" && c.size !== undefined && c.best !== undefined && c.size <= c.best;
}

export function isDone(r: BreakRound): boolean {
  return r.cracks.every((c) => c.state !== "open");
}

/** The list's marks, one per crack: ★ smallest possible, ● found, – shown to you, ○ still open. */
export function marks(r: BreakRound): string {
  return r.cracks
    .map((c) => (isSmallest(c) ? "★" : c.state === "found" ? "●" : c.state === "shown" ? "–" : "○"))
    .join("");
}

/** The same thing in words, for a screen reader. */
export function marksLabel(r: BreakRound): string {
  const found = r.cracks.filter((c) => c.state === "found").length;
  const best = r.cracks.filter(isSmallest).length;
  return `${found} of ${r.cracks.length} found${best ? `, ${best} with the smallest input` : ""}`;
}

/** What is left in a round, as one line over the cracks. */
export function goalLine(r: BreakRound): string {
  const open = r.cracks.filter((c) => c.state === "open").length;
  const total = r.cracks.length;
  if (open === total) return total === 1 ? "There is 1 way to break it." : `There are ${total} ways to break it.`;
  if (open > 0) return `${total - open} of ${total} found. ${open === 1 ? "One more is" : `${open} more are`} hiding.`;
  if (r.cracks.every((c) => isSmallest(c))) return "Fully broken, with the smallest inputs possible.";
  return r.cracks.some((c) => c.state === "found" && !isSmallest(c))
    ? "Fully broken. Can you do it with less?"
    : "All ways found.";
}

/** The headline of a try. */
export function verdict(t: BreakTry): string {
  if (!t.broke) return "It held.";
  if (t.how === "forever") return "It never came back!";
  if (t.how === "error") return "It crashed!";
  if (t.how === "changed") return "It changed your list!";
  return "Wrong answer!";
}

/** The line under the headline: what this try was worth. */
export function worth(t: BreakTry): string {
  if (!t.broke) return "";
  if (t.new.length > 1) return `${t.new.length} new cracks with one input: ${t.titles.join(" and ")}.`;
  if (t.smaller.length) return `Smaller than before: ${t.size} characters.`;
  if (t.new.length === 1) return "A new way in.";
  return t.titles.length ? `You know this one: ${t.titles.join(" and ")}.` : "A way in that isn't on our list. Nice.";
}

/** The next round to play after this one: the next not finished, going round once; null when all are done. */
export function nextRound(rounds: readonly BreakRound[], id: string): string | null {
  const at = rounds.findIndex((r) => r.id === id);
  const order = [...rounds.slice(at + 1), ...rounds.slice(0, Math.max(at, 0))];
  return order.find((r) => !isDone(r))?.id ?? null;
}

/** The round to open first: the one you were on, else the first not finished, else the first. */
export function firstRound(rounds: readonly BreakRound[], last: string | null): string | null {
  return (
    rounds.find((r) => r.id === last)?.id ?? rounds.find((r) => !isDone(r))?.id ?? rounds[0]?.id ?? null
  );
}

/** Which help is on offer: a hint for the next open crack, then being shown it; null when nothing is open. */
export function helpFor(r: BreakRound): "hint" | "show" | null {
  const open = r.cracks.filter((c) => c.state === "open");
  if (!open.length) return null;
  return open.some((c) => c.hint) ? "show" : "hint";
}
