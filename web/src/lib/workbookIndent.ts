/**
 * Backspace over an indent, the way a code editor does it.
 *
 * Tab in the Workbook box puts four spaces in, so Backspace taking them out
 * one at a time means four presses to undo one. When the caret sits in a
 * line's leading spaces (nothing but spaces before it on the line) and nothing
 * is selected, Backspace goes back to the previous multiple of `width`
 * instead: 6 spaces -> 4, 4 -> 0, 3 -> 0.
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
  if (!before || !/^ +$/.test(before)) return null;
  const keep = Math.floor((before.length - 1) / width) * width;
  const remove = before.length - keep;
  if (remove <= 1) return null;
  return { text: text.slice(0, from - remove) + text.slice(from), caret: from - remove };
}
