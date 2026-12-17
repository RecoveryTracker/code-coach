/**
 * A drag handle between a stacked list and the page under it. Only shown when the layout has stacked (CSS: below
 * 900 px); the list's height lives in the CSS variable --list-h on the wrapper, set by the owner from `height`.
 * Drag it, or focus it and use the arrow keys (Shift for bigger steps, Home/End for smallest/largest); a
 * double-click goes back to the default. Rules in lib/stackSplit.ts.
 */

import { useRef } from "react";
import { clampListHeight, keyHeight } from "../lib/stackSplit";

export default function StackSplit({
  height,
  onHeight,
  listRef,
  label,
}: {
  /** The list's height now (px), or null for the default. */
  height: number | null;
  onHeight: (h: number | null) => void;
  /** The list above (its height is measured when a drag starts) and, through its parent, the room there is. */
  listRef: React.RefObject<HTMLElement | null>;
  label: string;
}) {
  const drag = useRef<{ y: number; h: number; room: number } | null>(null);
  const room = () => listRef.current?.parentElement?.getBoundingClientRect().height ?? window.innerHeight;
  const now = () => height ?? listRef.current?.getBoundingClientRect().height ?? 0;

  return (
    <div
      className="stack-split"
      role="separator"
      aria-orientation="horizontal"
      aria-label={label}
      aria-valuenow={Math.round(now())}
      tabIndex={0}
      title="Drag to resize (double-click to reset)"
      onPointerDown={(e) => {
        e.preventDefault();
        e.currentTarget.setPointerCapture(e.pointerId);
        drag.current = { y: e.clientY, h: now(), room: room() };
      }}
      onPointerMove={(e) => {
        const d = drag.current;
        if (!d) return;
        onHeight(clampListHeight(d.h + (e.clientY - d.y), d.room));
      }}
      onPointerUp={(e) => {
        drag.current = null;
        e.currentTarget.releasePointerCapture(e.pointerId);
      }}
      onPointerCancel={() => {
        drag.current = null;
      }}
      onDoubleClick={() => onHeight(null)}
      onKeyDown={(e) => {
        const h = keyHeight(e.key, e.shiftKey, now(), room());
        if (h === null) return;
        e.preventDefault();
        onHeight(h);
      }}
    >
      <span aria-hidden="true" />
    </div>
  );
}
