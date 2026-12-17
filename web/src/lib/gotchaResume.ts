/**
 * The quiz (Gotchas), picking up where you left it.
 *
 * Leaving the tab (to copy a line into Free mode, say) unmounts the screen, and coming back used to deal a fresh card
 * and drop you out of the Daily 5. This keeps one snapshot per language of where you were - the card on screen, your
 * answer and its reveal if you had answered, the reasoning you were typing, whether you were playing the Daily 5 and the
 * last few cards shown - and hands it back when you return.
 *
 * Pure on purpose: tests/test_gotcha_resume.py bundles it with esbuild and runs it in node. The only impure part is
 * the storage at the bottom: a module-level Map (survives tab switches) and localStorage (survives a reload, a new
 * window and closing the app), both optional and both wrapped in try/catch, like brainResume.ts.
 *
 * Everything that counts (seen, right, streak, the Daily 5 dots, Momentum) is already on the server when you answer,
 * so nothing here can pay or count twice: this only decides what is on screen.
 */

import type { GotchaAnswer, GotchaCard } from "./gotchas";

/** Bumped when the snapshot's shape changes: an older one is dropped rather than guessed at. */
export const SNAPSHOT_VERSION = 1;
/** A snapshot older than this belongs to another sitting: dropped. */
export const MAX_AGE_MS = 12 * 60 * 60 * 1000;
/** The reasoning box holds 300 characters; a snapshot never carries more. */
const NOTE_MAX = 300;
/** How many of the cards just shown are kept (the server is asked not to deal them again). */
const RECENT_MAX = 10;

export type QuizSnapshot = {
  v: number;
  language: string;
  card: GotchaCard;
  /** The option you clicked, or null before answering. */
  chosen: number | null;
  /** The server's reply to that answer (the reveal), or null before answering. */
  result: GotchaAnswer | null;
  note: string;
  noteOpen: boolean;
  daily: boolean;
  /** The ids just shown, so the next card is not one of them. */
  recent: string[];
  savedAt: number;
};

export function resumeKey(language: string): string {
  return `code-coach:gotchas-place:${language}`;
}

/** A snapshot of what is on screen. An answer still on its way (chosen, no result yet) is saved as not answered. */
export function makeSnapshot(a: {
  card: GotchaCard;
  chosen: number | null;
  result: GotchaAnswer | null;
  note: string;
  noteOpen: boolean;
  daily: boolean;
  recent: string[];
  now: number;
}): QuizSnapshot {
  const answered = a.result !== null && a.chosen !== null;
  return JSON.parse(
    JSON.stringify({
      v: SNAPSHOT_VERSION,
      language: a.card.language,
      card: a.card,
      chosen: answered ? a.chosen : null,
      result: answered ? a.result : null,
      note: a.note.slice(0, NOTE_MAX),
      noteOpen: a.noteOpen,
      daily: a.daily,
      recent: a.recent.slice(-RECENT_MAX),
      savedAt: a.now,
    }),
  ) as QuizSnapshot;
}

export function serialize(s: QuizSnapshot): string {
  return JSON.stringify(s);
}

const isObj = (x: unknown): x is Record<string, unknown> => typeof x === "object" && x !== null && !Array.isArray(x);

/** A snapshot read back from storage, or null when it is not one (corrupt, another version, the wrong shape). */
export function parseSnapshot(text: string | null | undefined): QuizSnapshot | null {
  if (!text) return null;
  let s: unknown;
  try {
    s = JSON.parse(text);
  } catch {
    return null;
  }
  if (!isObj(s) || s.v !== SNAPSHOT_VERSION) return null;
  const card = s.card;
  if (!isObj(card) || typeof card.id !== "string" || !card.id || typeof card.language !== "string") return null;
  if (typeof card.code !== "string" || !Array.isArray(card.options) || !card.options.length) return null;
  if (!isObj(card.summary)) return null;
  if (s.language !== card.language || typeof s.savedAt !== "number") return null;
  if (typeof s.note !== "string" || typeof s.noteOpen !== "boolean" || typeof s.daily !== "boolean") return null;
  if (!Array.isArray(s.recent) || !s.recent.every((r) => typeof r === "string")) return null;
  if (s.result !== null || s.chosen !== null) {
    const r = s.result;
    if (!isObj(r) || typeof r.correct !== "boolean" || typeof r.answer_index !== "number" || !isObj(r.summary)) return null;
    const c = s.chosen;
    if (typeof c !== "number" || !Number.isInteger(c) || c < 0 || c >= card.options.length) return null;
  }
  return s as QuizSnapshot;
}

/** Why a snapshot cannot be used now ("" when it can). */
export function staleReason(s: QuizSnapshot, language: string, now: number): string {
  if (s.language !== language) return "another language";
  if (now - s.savedAt > MAX_AGE_MS) return "too old";
  if (s.savedAt - now > 60_000) return "saved in the future";
  return "";
}

/* ── Where it is kept ── */

export type TextStore = Pick<Storage, "getItem" | "setItem" | "removeItem">;

const memory = new Map<string, QuizSnapshot>();

/** For tests: forget the module-level copies (a page reload does this for real). */
export function forgetMemory(): void {
  memory.clear();
}

function keptStore(): TextStore | null {
  try {
    return typeof window !== "undefined" && window.localStorage ? window.localStorage : null;
  } catch {
    return null;
  }
}

export function saveSnapshot(s: QuizSnapshot, store: TextStore | null = keptStore()): void {
  memory.set(s.language, s);
  try {
    store?.setItem(resumeKey(s.language), serialize(s));
  } catch {
    /* a full or refused store: the in-page copy still covers a tab switch */
  }
}

export function clearSnapshot(language: string, store: TextStore | null = keptStore()): void {
  memory.delete(language);
  try {
    store?.removeItem(resumeKey(language));
  } catch {
    /* nothing to do */
  }
}

/** The language's place, if there is one that can still be used; a stale or corrupt one is removed. */
export function loadResumable(language: string, now: number, store: TextStore | null = keptStore()): QuizSnapshot | null {
  let s: QuizSnapshot | null = memory.get(language) ?? null;
  if (!s) {
    try {
      s = parseSnapshot(store?.getItem(resumeKey(language)));
    } catch {
      s = null;
    }
  }
  if (!s || staleReason(s, language, now)) {
    clearSnapshot(language, store);
    return null;
  }
  return s;
}
