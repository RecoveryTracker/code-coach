/**
 * Backspace over an indent, the way a code editor does it.
 *
 * Tab in the Workbook box puts four spaces in, so Backspace taking them out
 * one at a time means four presses to undo one. With nothing selected and
 * spaces right before the caret, Backspace takes back a whole Tab's worth:
 *
 * - in a line's leading spaces, back to the previous multiple of `width`
 *   (6 spaces -> 4, 4 -> 0, 3 -> 0), like a code editor's tab stops;
 * - after code on the line (Tab pressed after `print(1)`), up to `width`
 *   spaces, the same amount Shift+Tab takes back.
 *
 * Returns the new text and caret, or null when Backspace should do its usual
 * single-character delete.
 */
export function backspaceIndent(
  text: string,
  from: number,
  to: number,
  width = 4,
): { text: string; caret: number } | null {
  if (from !== to || from === 0) return null;
  const lineStart = text.lastIndexOf("\n", from - 1) + 1;
  const before = text.slice(lineStart, from);
  const run = before.length - before.replace(/ +$/, "").length;
  if (run === 0) return null;
  const remove =
    run === before.length
      ? before.length - Math.floor((before.length - 1) / width) * width
      : Math.min(run, width);
  if (remove <= 1) return null;
  return { text: text.slice(0, from - remove) + text.slice(from), caret: from - remove };
}
