/**
 * Web Lab: the screen's types and pure rules (WebLab.tsx). Tested in node by tests/test_weblab_ui.py.
 */

export interface WebLabChallenge {
  id: string;
  title: string;
  level: number;
  skill: string;
  start: string;
  brief: string;
  /** The hints shown so far (one more per "Show a hint"). */
  hints: string[];
  hints_total: number;
  solved: boolean;
  solved_on: string;
  /** Only once solved. */
  why?: string;
  fix?: string;
  h1?: string;
}

export interface WebLabOverview {
  url: string;
  running: boolean;
  skills: { id: string; name: string }[];
  challenges: WebLabChallenge[];
  solved: number;
}

export interface WebLabFlagResult {
  right: boolean;
  first: boolean;
  note: string;
  challenge: WebLabChallenge;
}

/** The challenges under their skill headings, in the server's skill order; empty headings left out. */
export function groupBySkill(
  skills: readonly { id: string; name: string }[],
  challenges: readonly WebLabChallenge[],
): { id: string; name: string; challenges: WebLabChallenge[] }[] {
  return skills
    .map((s) => ({ ...s, challenges: challenges.filter((c) => c.skill === s.id) }))
    .filter((g) => g.challenges.length > 0);
}

export function levelLabel(level: number): string {
  return level <= 1 ? "Look around" : level === 2 ? "Change what you send" : "Bend a filter";
}

export function progressLine(solved: number, total: number): string {
  if (solved === 0) return `${total} flags to find`;
  if (solved >= total) return `All ${total} flags found`;
  return `${solved} of ${total} flags found`;
}

/** The next challenge to suggest: the first unsolved one in list order (null when all are solved). */
export function nextUp(challenges: readonly WebLabChallenge[]): string | null {
  return challenges.find((c) => !c.solved)?.id ?? null;
}

/** The address to open for a challenge: the lab's url and the challenge's start path. */
export function startUrl(base: string, start: string): string {
  return base.replace(/\/+$/, "") + (start.startsWith("/") ? start : `/${start}`);
}

/** The hint button's words: "Show a hint (1 of 3)", then "Another hint (2 of 3)", then nothing. */
export function hintButton(shown: number, total: number): string | null {
  if (shown >= total) return null;
  return `${shown === 0 ? "Show a hint" : "Another hint"} (${shown + 1} of ${total})`;
}

/** Tidy what was pasted: FLAG{...} found inside a longer copy (a whole line, "backup_key = FLAG{...}"). */
export function cleanFlag(text: string): string {
  const m = /FLAG\{[^}\s]*\}/i.exec(text);
  return m ? m[0] : text.trim();
}
