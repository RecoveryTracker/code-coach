/**
 * The divider between a stacked page list and the page under it (the Workbook below 900 px wide).
 *
 * Pure, so tests/test_stack_split.py runs it in node. The list's height is the user's: dragged, or moved with the
 * arrow keys on the divider, and kept in localStorage. It never shrinks below a sliver that still shows a page or
 * two, and never grows so far that the exercise under it has no room.
 */

/** The list is never shorter than this (px): a heading and a row still show, so it can be dragged back. */
export const MIN_LIST = 72;
/** The page under the list always keeps at least this much (px). */
export const MIN_REST = 180;
/** One arrow-key press on the divider (px); with Shift, a bigger step. */
export const KEY_STEP = 24;
export const KEY_STEP_BIG = 96;

/** `height` held between MIN_LIST and the room left once the page below keeps MIN_REST (rounded to whole px). */
export function clampListHeight(height: number, container: number): number {
  const max = Math.max(MIN_LIST, container - MIN_REST);
  if (!Number.isFinite(height)) return Math.min(max, Math.max(MIN_LIST, Math.round(container * 0.32)));
  return Math.round(Math.min(max, Math.max(MIN_LIST, height)));
}

/** The height after a key on the divider, or null for a key it does not use. Home/End: smallest and largest. */
export function keyHeight(key: string, shift: boolean, height: number, container: number): number | null {
  const step = shift ? KEY_STEP_BIG : KEY_STEP;
  switch (key) {
    case "ArrowUp":
      return clampListHeight(height - step, container);
    case "ArrowDown":
      return clampListHeight(height + step, container);
    case "Home":
      return clampListHeight(0, container);
    case "End":
      return clampListHeight(container, container);
    default:
      return null;
  }
}

/** A saved height read back: a positive number of px, or null (nothing saved, or junk). */
export function parseHeight(text: string | null | undefined): number | null {
  if (!text) return null;
  const n = Number(text);
  return Number.isFinite(n) && n > 0 ? Math.round(n) : null;
}
