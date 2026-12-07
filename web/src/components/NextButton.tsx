/**
 * "Next ›" for the action row of a list-of-exercises tab: the item after this one in the list (lib/nextItem.ts).
 * It is always there - you can move on whether or not you answered - and its title names where it goes.
 */

import { nextInList } from "../lib/nextItem";

export default function NextButton<T extends { id: string }>({
  items,
  current,
  nameOf,
  onGo,
}: {
  /** The list in the order the side panel shows it. */
  items: readonly T[];
  current: string;
  nameOf: (item: T) => string;
  onGo: (id: string) => void;
}) {
  const next = nextInList(items, current);
  if (!next) return null;
  return (
    <button
      type="button"
      className="ws-btn"
      data-testid="next-item"
      onClick={() => onGo(next.id)}
      title={`Next: ${nameOf(next)}`}
    >
      Next ›
    </button>
  );
}
