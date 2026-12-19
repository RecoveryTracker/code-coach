/**
 * Concepts: the pure rules behind the screen (grouping, which cards a run deals, keys, counts).
 * Tested in node by tests/test_concepts_ui.py.
 */

export type ConceptMarks = { seen: string[]; had: string[]; again: string[] };

type Q = { key: string };
type T = { id: string; group: string; questions: Q[] };

/** The headings, in the order the screen shows them (the server's concepts.GROUPS). Unknown ones go last. */
export const GROUP_ORDER = [
  "Your language",
  "Interview basics",
  "Git & the command line",
  "Networks & APIs",
  "Memory",
  "Web",
  "Security",
  "Systems",
  "Machine learning",
  "Versions & history",
  "Culture",
];

/** Topics filed under their headings, headings in GROUP_ORDER, topics in the order given. */
export function grouped<X extends T>(topics: X[]): { group: string; topics: X[] }[] {
  const out: { group: string; topics: X[] }[] = [];
  for (const t of topics) {
    const g = t.group || "Other";
    let row = out.find((r) => r.group === g);
    if (!row) {
      row = { group: g, topics: [] };
      out.push(row);
    }
    row.topics.push(t);
  }
  const rank = (g: string) => {
    const i = GROUP_ORDER.indexOf(g);
    return i === -1 ? GROUP_ORDER.length : i;
  };
  return out.sort((a, b) => rank(a.group) - rank(b.group));
}

export type Filter = "all" | "unseen" | "again";

/** The question indexes a run deals: every one, the ones never revealed, or the ones marked "not yet". */
export function dealt(topic: T, marks: ConceptMarks, filter: Filter): number[] {
  const seen = new Set(marks.seen);
  const again = new Set(marks.again);
  return topic.questions
    .map((q, i) => ({ q, i }))
    .filter(({ q }) => filter === "all" || (filter === "unseen" ? !seen.has(q.key) : again.has(q.key)))
    .map(({ i }) => i);
}

/** Shuffle with a given random source (seedable in tests). Never changes the input. */
export function shuffled<X>(items: X[], rng: () => number): X[] {
  const out = items.slice();
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** How many of a topic's questions were revealed, known ("had") and marked again. */
export function counts(topic: T, marks: ConceptMarks): { seen: number; had: number; again: number; total: number } {
  const has = (list: string[]) => {
    const s = new Set(list);
    return topic.questions.filter((q) => s.has(q.key)).length;
  };
  return { seen: has(marks.seen), had: has(marks.had), again: has(marks.again), total: topic.questions.length };
}

/** Apply a verdict locally (the same rule as the server's store.mark), so the screen updates before the reply. */
export function applyMark(marks: ConceptMarks, key: string, verdict: "seen" | "had" | "again"): ConceptMarks {
  const add = (list: string[]) => (list.includes(key) ? list : [...list, key]);
  const drop = (list: string[]) => list.filter((k) => k !== key);
  return {
    seen: add(marks.seen),
    had: verdict === "had" ? add(marks.had) : verdict === "again" ? drop(marks.had) : marks.had,
    again: verdict === "again" ? add(marks.again) : verdict === "had" ? drop(marks.again) : marks.again,
  };
}

export type CardKey = "reveal" | "had" | "again" | "next" | "back" | null;

/**
 * What a key press does on a flashcard. Before the answer is shown, Space/Enter reveal it; after, K or Y is
 * "I had it", J or N is "Not yet", Enter / right arrow go on. Left arrow goes back. Nothing while typing or with a
 * modifier held.
 */
export function cardKey(
  key: string,
  revealed: boolean,
  opts: { typing?: boolean; modifier?: boolean } = {},
): CardKey {
  if (opts.typing || opts.modifier) return null;
  if (key === "ArrowLeft") return "back";
  if (!revealed) return key === " " || key === "Enter" ? "reveal" : null;
  const k = key.toLowerCase();
  if (k === "k" || k === "y") return "had";
  if (k === "j" || k === "n") return "again";
  if (key === "Enter" || key === "ArrowRight" || key === " ") return "next";
  return null;
}

/** "Question 3 of 12" - or, when a run is filtered, says what it is a run of. */
export function positionLine(at: number, of: number, filter: Filter): string {
  if (of === 0) return filter === "again" ? "Nothing marked Not yet here" : "You have seen every question here";
  const what = filter === "unseen" ? " not seen yet" : filter === "again" ? " marked Not yet" : "";
  return `Question ${at + 1} of ${of}${what}`;
}
