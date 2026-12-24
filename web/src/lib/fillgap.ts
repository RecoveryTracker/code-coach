/**
 * Fill the gap: the screen's pure rules (tests/test_fillgap_ui.py). What is taken out of a program, and whether what
 * you typed works, is decided in code_coach/fillgap.
 */

import type { Syntax } from "./codeColors";

export interface GapPage {
  id: string;
  number: number;
  name: string;
  tier: string;
  /** One per step: passed or not. */
  passed: boolean[];
}

export interface GapOverview {
  language: string;
  language_name: string;
  syntax: Syntax;
  steps: { name: string; asks: string }[];
  files: { path: string; text: string }[];
  pages: GapPage[];
}

export interface GapRound {
  page: string;
  step: number;
  turn: number;
  teaches: string;
  prompt: string;
  expect: string;
  /** The program around its gaps: one more piece than there are gaps. */
  around: string[];
  /** How many different programs this step has. */
  programs: number;
}

export interface GapCheck {
  passed: boolean;
  stdout: string;
  stderr: string;
  expect: string;
  failed_to_run: boolean;
  problem: string;
  steps: boolean[];
  /** This step was passed for the first time. */
  new: boolean;
}

/** Steps passed on a page: its check marks. */
export const checksOf = (page: GapPage): number => page.passed.filter(Boolean).length;

/** The page to open: the one you were on, else the first with a step to go, else the first. */
export function firstPage(pages: GapPage[], last: string | null): string | null {
  if (last && pages.some((p) => p.id === last)) return last;
  return (pages.find((p) => p.passed.includes(false)) ?? pages[0])?.id ?? null;
}

/** The step to open a page at: the first not passed, or the hardest when all are. */
export function firstStep(page: GapPage): number {
  const i = page.passed.indexOf(false);
  return i === -1 ? page.passed.length - 1 : i;
}

export type After = { kind: "step"; step: number } | { kind: "workbook" } | { kind: "again" };

/** What comes after a finished round. One you had a piece shown in is done again, with another program. */
export function after(step: number, steps: number, helped: boolean): After {
  if (helped) return { kind: "again" };
  return step + 1 < steps ? { kind: "step", step: step + 1 } : { kind: "workbook" };
}

/** The first empty gap after `from`, going round to the start; null when every gap has something in it. */
export function nextEmpty(typed: string[], from: number): number | null {
  for (let k = 1; k <= typed.length; k++) {
    const i = (from + k) % typed.length;
    if (!typed[i].trim()) return i;
  }
  return null;
}

/** How wide a gap's box is, in characters. It grows with what you type, and says nothing about what is missing. */
export const boxWidth = (typed: string): number => Math.max(4, typed.length + 1);

/** The page before or after this one, or null at an end. */
export function neighbour(pages: GapPage[], id: string, by: 1 | -1): string | null {
  return pages[pages.findIndex((p) => p.id === id) + by]?.id ?? null;
}

/** A page in the list: "6. Your first loop  ✓✓·". */
export function pageLabel(page: GapPage): string {
  const marks = page.passed.map((on) => (on ? "✓" : "·")).join("");
  return `${page.number}. ${page.name}${checksOf(page) ? `  ${marks}` : ""}`;
}

/** The pages under their section headings, in the book's order. */
export function sections(pages: GapPage[]): { tier: string; pages: GapPage[] }[] {
  const out: { tier: string; pages: GapPage[] }[] = [];
  for (const page of pages) {
    const last = out.find((s) => s.tier === page.tier);
    if (last) last.pages.push(page);
    else out.push({ tier: page.tier, pages: [page] });
  }
  return out;
}

/** The line under the program once it has been checked. */
export function verdict(check: GapCheck, helped: boolean): string {
  if (check.problem) return check.problem;
  if (check.failed_to_run) return "It did not run. The message below says where it stopped.";
  if (!check.passed) return "It ran, but it printed something else.";
  return helped ? "That works. You were shown a piece, so do another one to earn the check." : "That works.";
}
