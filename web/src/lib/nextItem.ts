/**
 * The Next button's rule, shared by every list-of-exercises tab (Styles, Predict, Forms, Magnets...).
 *
 * Next is the item AFTER the current one in the list on the left, top to bottom, wrapping from the last to the
 * first - the same order you read the list in, like the Workbook's Next. (The "Next up" chip at the top of the list
 * is the other rule: the least practised one.) Nothing when the list has fewer than two items; the first item
 * when the current one is not in the list.
 */
export function nextInList<T extends { id: string }>(items: readonly T[], currentId: string): T | null {
  if (items.length < 2) return null;
  const at = items.findIndex((x) => x.id === currentId);
  if (at < 0) return items[0];
  return items[(at + 1) % items.length];
}
