/**
 * Code Magnets: the pure rules (no React), tested in node by
 * tests/test_magnets_ui.py.
 *
 * A Piece carries the stage it belongs to and its place inside that stage
 * (`stage`, `at`), as the server sends them. The screen never shows those
 * except through a hint; they exist so a hint can make one correct move.
 */

export type Piece = { key: number; text: string; stage: number; at: number };
export type Bin = { label: string; size: number; pieces: Piece[] };
export type Board = { tray: Piece[]; bins: Bin[] };

/** The intended lines of every stage, in order (from every piece on the board). */
export function intended(board: Board): string[][] {
  const all = [...board.tray, ...board.bins.flatMap((b) => b.pieces)];
  return board.bins.map((_, s) =>
    all
      .filter((p) => p.stage === s)
      .sort((a, b) => a.at - b.at)
      .map((p) => p.text),
  );
}

/**
 * Whether the order of lines inside a stage is fixed by the program's
 * structure. A stage with an indented line or a block closer cannot be freely
 * reordered; a stage of flush-left statements might be (two independent
 * statements print the same either way round), and without running code the
 * hint cannot tell, so it never calls such an order a mistake. Checking
 * still decides by output.
 */
export function orderIsFixed(lines: string[]): boolean {
  return lines.some((l) => /^\s/.test(l) || /^\s*[}\])]/.test(l));
}

/**
 * The wrongly placed magnets, top to bottom (stage by stage, line by line).
 * A placed magnet is wrong when its stage's intended lines do not include it
 * (counting equal lines once each), or, in a stage whose order is fixed, when
 * it sits after a line it should come before. Loose magnets are never wrong.
 */
export function mistakes(board: Board): number[] {
  const want = intended(board);
  const out: number[] = [];
  board.bins.forEach((bin, s) => {
    const free = [...want[s]];
    const ok: { key: number; idx: number }[] = [];
    const used = new Array(want[s].length).fill(false);
    const wrongHere = new Set<number>();
    for (const p of bin.pieces) {
      const at = free.indexOf(p.text);
      if (at < 0) {
        wrongHere.add(p.key);
        continue;
      }
      free[at] = "\u0000consumed";
      // Its intended index: the first unused equal line in the intended order.
      let idx = want[s].findIndex((t, i) => t === p.text && !used[i]);
      if (idx < 0) idx = at;
      used[idx] = true;
      ok.push({ key: p.key, idx });
    }
    if (orderIsFixed(want[s])) {
      let highest = -1;
      for (const o of ok) {
        if (o.idx < highest) wrongHere.add(o.key);
        else highest = o.idx;
      }
    }
    bin.pieces.forEach((p) => {
      if (wrongHere.has(p.key)) out.push(p.key);
    });
  });
  return out;
}

/** What a hint press has revealed so far; the screen resets `revealed`/`clean` when the arrangement changes. */
export type HintState = { revealed: number; clean: boolean; hints: number };

/** One press of Hint: mark one more wrong magnet, or (once) confirm there are no more. */
export function hintPress(board: Board, st: HintState): HintState {
  if (st.revealed < mistakes(board).length) {
    return { revealed: st.revealed + 1, clean: false, hints: st.hints + 1 };
  }
  if (!st.clean) return { ...st, clean: true, hints: st.hints + 1 };
  return st;
}

/** The line under the board after a hint press that had nothing new to mark. */
export function hintStatus(board: Board, revealed: number): string {
  const total = mistakes(board).length;
  if (total > 0 && revealed >= total) return "That is every mistake among the placed lines.";
  return board.tray.length
    ? "Every placed line is right; keep placing."
    : "No mistakes left among the placed lines.";
}

/** Per stage: true when its set of lines is exactly the intended one (order ignored). */
export function stageMarks(board: Board): boolean[] {
  const want = intended(board);
  return board.bins.map((b, s) => {
    const a = b.pieces.map((p) => p.text).sort();
    const w = [...want[s]].sort();
    return a.length === w.length && a.every((t, i) => t === w[i]);
  });
}

/** "· 3 lines" */
export function linesLabel(n: number): string {
  return `${n} ${n === 1 ? "line" : "lines"}`;
}

/** Empty slots left in a stage (never negative). */
export function emptySlots(bin: Bin): number {
  return Math.max(0, bin.size - bin.pieces.length);
}

/** The ending of the solved message: hints used, and whether the output was looked at. */
export function cluesLabel(hints: number, outputShown: boolean): string {
  const h = hints > 0 ? `${hints} ${hints === 1 ? "hint" : "hints"}` : "";
  if (h && outputShown) return `with ${h}, output shown`;
  if (h) return `with ${h}`;
  if (outputShown) return "with the output shown";
  return "with no clues";
}

/** Whether a key press is the Hint key: H, no Ctrl/Alt/Meta, not while typing. */
export function isHintKey(e: KeyLike): boolean {
  return isLetterKey(e, "h");
}

/** Whether a key press is the Show-the-output key: O, same rules as H. */
export function isOutputKey(e: KeyLike): boolean {
  return isLetterKey(e, "o");
}

type KeyLike = {
  key: string;
  ctrlKey?: boolean;
  altKey?: boolean;
  metaKey?: boolean;
  repeat?: boolean;
  target?: EventTarget | { tagName?: string; isContentEditable?: boolean } | null;
};

function isLetterKey(e: KeyLike, letter: string): boolean {
  if (e.key.toLowerCase() !== letter) return false;
  if (e.ctrlKey || e.altKey || e.metaKey || e.repeat) return false;
  const t = e.target as { tagName?: string; isContentEditable?: boolean } | null | undefined;
  const tag = (t?.tagName ?? "").toUpperCase();
  if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return false;
  if (t?.isContentEditable) return false;
  return true;
}
