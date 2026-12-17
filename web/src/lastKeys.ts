/**
 * Where each mode remembers the item you were on.
 *
 * Every practice screen keeps a "last" key in localStorage so that coming
 * back lands where you left. The session queue uses the same keys the other
 * way round: to send you to a particular item, it writes the key and then
 * switches mode, and the mode picks it up on the way in.
 *
 * That only works while both sides agree on the spelling, so the spellings
 * live here and both sides import them. They were duplicated at first —
 * seven constants in seven components and a copy of the list in the session
 * — which is a rename away from a queue that silently sends you to whatever
 * you last looked at instead of what it says on the card.
 */

import type { Mode } from "./components/ModeBar";

export const LAST_KEYS = {
  forms: "code-coach:kata-last",
  predict: "code-coach:predict-last",
  styles: "code-coach:css-last",
  drills: "code-coach:drill-last",
  magnets: "code-coach:magnet-last",
  errors: "code-coach:error-last",
  trace: "code-coach:trace-last",
  bughunt: "code-coach:bughunt-last",
  regex: "code-coach:regex-last",
  puzzles: "code-coach:puzzles-last",
  cases: "code-coach:cases-last",
  flutter: "code-coach:flutter-last",
  react: "code-coach:react-last",
  tickets: "code-coach:tickets-last",
} as const;

export type Practice = keyof typeof LAST_KEYS;

/**
 * Which screen each kind of item lives on.
 *
 * Mostly one-to-one, with one exception: the typing drills are the second
 * half of the HTML & CSS screen rather than a mode of their own, so getting
 * to one means opening that screen on the right half as well.
 */
export const MODE_FOR: Record<Practice, Mode> = {
  forms: "katas",
  predict: "predict",
  styles: "styles",
  drills: "styles",
  magnets: "magnets",
  errors: "errors",
  trace: "trace",
  bughunt: "bughunt",
  regex: "regex",
  puzzles: "puzzles",
  cases: "cases",
  flutter: "flutter",
  react: "react",
  tickets: "tickets",
};

/** The HTML & CSS screen's own tab, which the drills live behind. */
export const CSS_HALF_KEY = "code-coach:css-half";

/**
 * Point a mode at one item, and say which screen to open.
 *
 * Writing the key rather than passing the id through props is deliberate:
 * every screen already reads this on mount, so the queue needs no new way
 * in, and landing from the queue is the same code path as coming back to
 * what you were doing.
 */
export function aimAt(practice: Practice, itemId: string): Mode {
  try {
    localStorage.setItem(LAST_KEYS[practice], itemId);
    if (practice === "drills") localStorage.setItem(CSS_HALF_KEY, "type");
    if (practice === "styles") localStorage.setItem(CSS_HALF_KEY, "read");
  } catch {
    /* a blocked store means it opens on whatever it opened on last */
  }
  return MODE_FOR[practice];
}

/**
 * The quest log's aims for the modes that are not session sources: a Workbook page, a Brain Drills activity, a Web
 * Lab challenge. These are ONE-SHOT (`takeAim` reads and removes), unlike the "last" keys above: a quest's Go lands
 * on the item once, and the next ordinary visit opens where you really were.
 */
export const QUEST_AIM_KEYS = {
  workbook: "code-coach:workbook-aim",
  brain: "code-coach:brain-aim",
  weblab: "code-coach:weblab-aim",
  concepts: "code-coach:concepts-aim",
} as const;

export type QuestAim = keyof typeof QUEST_AIM_KEYS;

/** Point any quest objective's mode at its item and say which tab to open (session kinds go through aimAt). */
export function aimQuest(kind: string, itemId: string): Mode | null {
  if (kind in QUEST_AIM_KEYS) {
    try {
      localStorage.setItem(QUEST_AIM_KEYS[kind as QuestAim], itemId);
    } catch {
      /* opens where it opened last */
    }
    return kind as QuestAim;
  }
  if (kind in LAST_KEYS) return aimAt(kind as Practice, itemId);
  return null;
}

/** Read and clear a quest aim ("" when there is none). */
export function takeAim(kind: QuestAim): string {
  try {
    const got = localStorage.getItem(QUEST_AIM_KEYS[kind]) ?? "";
    localStorage.removeItem(QUEST_AIM_KEYS[kind]);
    return got;
  } catch {
    return "";
  }
}
