/**
 * Gotchas' "Walk through it": the pure rules behind the step-through (GotchaWalk.tsx).
 *
 * The tracer (/api/visualize) hands back one snapshot per line, taken just BEFORE that line runs. This turns
 * those snapshots into frames a person can follow: which line is next, every variable's value, what the line
 * before it changed, which names are the very same object (the heart of most Python traps), and what has been
 * printed so far. A last frame shows where the program ended up, since no line snapshot can show what the last
 * line did. Kept free of React so tests/test_gotcha_walk.py can run it in node.
 */

import type { VisualizeResult, VizHeapEntry, VizValue } from "../types";

type Heap = Record<string, VizHeapEntry>;

/** The languages the tracer can step through (the server's "tracer" languages). */
export function canWalk(language: string): boolean {
  return language === "python" || language === "javascript" || language === "dart";
}

export interface WalkVar {
  name: string;
  text: string;
  /** The heap id this name points at (only for lists, dicts, objects...), to spot shared objects. */
  ref: number | null;
  kind: string;
}

export interface WalkChange {
  name: string;
  /** "new": the name appeared; "changed": it now shows a different value; "gone": it went out of scope. */
  how: "new" | "changed" | "gone";
  before: string;
  after: string;
}

export interface WalkFrame {
  /** The line about to run (1-based), or null on the last frame. */
  line: number | null;
  /** "" at the top level, else the function the program is inside. */
  func: string;
  vars: WalkVar[];
  /** What the step before this one did to the variables (empty on the first frame). */
  changes: WalkChange[];
  /** Groups of two or more names that are the very same object right now. */
  shared: { names: string[]; kind: string }[];
  /** Printed so far, when the tracer knows (Python); null when only the whole output is known. */
  printed: string | null;
  /** The last frame: the program has stopped. */
  done: boolean;
  /** A function is handing back this value (shown on its return frame). */
  returned: string | null;
}

const PY_LIKE = new Set(["python"]);

function prim(v: Extract<VizValue, { k: "prim" }>, language: string): string {
  const py = PY_LIKE.has(language);
  if (v.t === "none") return py ? "None" : "null";
  if (v.t === "bool") return v.v ? (py ? "True" : "true") : py ? "False" : "false";
  if (v.t === "str") {
    const q = py ? "'" : '"';
    return `${q}${String(v.v)}${v.clipped ? "…" : ""}${q}`;
  }
  return String(v.v);
}

/** One value as a short line of text, the way the language would print it inside a list. */
export function valueText(v: VizValue, heap: Heap, language: string, depth = 0): string {
  if (v.k === "prim") return prim(v, language);
  const e = heap[String(v.id)];
  if (!e) return "·";
  if (depth > 2) return "…";
  const inner = (x: VizValue) => valueText(x, heap, language, depth + 1);
  switch (e.k) {
    case "list": {
      const items = e.items.map(inner);
      if (e.n > e.items.length) items.push("…");
      if (e.tuple) return items.length === 1 ? `(${items[0]},)` : `(${items.join(", ")})`;
      return `[${items.join(", ")}]`;
    }
    case "set":
      return e.n === 0 && PY_LIKE.has(language) ? "set()" : `{${e.items.map(inner).join(", ")}}`;
    case "dict":
      return `{${e.pairs.map(([k, val]) => `${inner(k)}: ${inner(val)}`).join(", ")}}`;
    case "obj": {
      const fields = Object.entries(e.fields).map(([k, val]) => `${k}=${inner(val)}`);
      return `${e.cls}(${fields.join(", ")})`;
    }
    default:
      return e.v;
  }
}

/** What sort of thing a reference is, in a word ("list", "dict"...), for "the same list" lines. */
function kindOf(v: VizValue, heap: Heap): string {
  if (v.k === "prim") return v.t;
  const e = heap[String(v.id)];
  if (!e) return "object";
  if (e.k === "list") return e.tuple ? "tuple" : "list";
  if (e.k === "obj") return `${e.cls} object`;
  if (e.k === "opaque") return e.cls;
  return e.k;
}

/** Functions, classes and modules are not data: the walk-through leaves them out. */
function isMachinery(v: VizValue, heap: Heap, language: string): boolean {
  // The JavaScript tracer sends a function as the string "function " + its source.
  if (v.k === "prim") {
    return language === "javascript" && v.t === "str" &&
      /^function (function|class|async|\(|[\w$]+\s*=>|[\w$]+\s*\()/.test(String(v.v));
  }
  const e = heap[String(v.id)];
  if (!e || e.k !== "opaque") return false;
  return /^(function|builtin_function_or_method|method|module|type|class|Closure|Function)$/i.test(e.cls) ||
    /^<(function|class|module|built-in)/.test(e.v) || /^(function|class)\b/.test(e.v);
}

export function varsOf(vars: Record<string, VizValue>, heap: Heap, language: string): WalkVar[] {
  return Object.entries(vars)
    .filter(([name, v]) => !name.startsWith("__") && !isMachinery(v, heap, language))
    .map(([name, v]) => ({
      name,
      text: valueText(v, heap, language),
      ref: v.k === "ref" ? v.id : null,
      kind: kindOf(v, heap),
    }));
}

/** Names that point at the very same list/dict/object (two names, one thing). */
export function sharedGroups(vars: readonly WalkVar[]): { names: string[]; kind: string }[] {
  const by = new Map<number, WalkVar[]>();
  for (const v of vars) {
    if (v.ref === null) continue;
    const list = by.get(v.ref) ?? [];
    list.push(v);
    by.set(v.ref, list);
  }
  return [...by.values()].filter((g) => g.length > 1).map((g) => ({ names: g.map((v) => v.name), kind: g[0].kind }));
}

/** What changed between two frames of the SAME function (a call or a return is a new scope, not a change). */
export function changesBetween(prev: readonly WalkVar[], cur: readonly WalkVar[]): WalkChange[] {
  const before = new Map(prev.map((v) => [v.name, v.text]));
  const after = new Map(cur.map((v) => [v.name, v.text]));
  const out: WalkChange[] = [];
  for (const v of cur) {
    const was = before.get(v.name);
    if (was === undefined) out.push({ name: v.name, how: "new", before: "", after: v.text });
    else if (was !== v.text) out.push({ name: v.name, how: "changed", before: was, after: v.text });
  }
  for (const v of prev) {
    if (!after.has(v.name)) out.push({ name: v.name, how: "gone", before: v.text, after: "" });
  }
  return out;
}

/** The program's own top level: Python's module, a JavaScript file's top level, Dart's main(). */
export function topLevel(func: string, language: string): boolean {
  return func === "<module>" || func === "" || func === "(anonymous)" || (language === "dart" && func === "main");
}

/** The frames to step through, built from one /api/visualize answer. */
export function walkFrames(result: VisualizeResult, language: string): WalkFrame[] {
  const frames: WalkFrame[] = [];
  const steps = result.steps ?? [];
  steps.forEach((s, i) => {
    const vars = varsOf(s.vars, s.heap, language);
    const prev = i > 0 ? steps[i - 1] : null;
    const sameScope = prev !== null && prev.func === s.func && !prev.returned;
    const changes = sameScope ? changesBetween(frames[i - 1].vars, vars) : [];
    frames.push({
      line: s.line,
      func: topLevel(s.func, language) ? "" : s.func,
      vars,
      changes,
      shared: language === "dart" ? [] : sharedGroups(vars),
      printed: typeof s.out === "number" ? (result.stdout ?? "").slice(0, s.out) : null,
      done: false,
      returned: s.returned ? valueText(s.returned, s.heap, language) : null,
    });
  });
  // The end: where the program stopped. Python sends its final variables; elsewhere the last snapshot is the
  // nearest thing (taken before the last line ran, so it shows no changes of its own).
  const last = frames[frames.length - 1];
  const finalVars = result.final ? varsOf(result.final.vars, result.final.heap, language) : null;
  const topLast = [...frames].reverse().find((f) => f.func === "");
  const endVars = finalVars ?? (last ? last.vars : []);
  frames.push({
    line: null,
    func: "",
    vars: endVars,
    changes: finalVars && topLast ? changesBetween(topLast.vars, finalVars) : [],
    // Dart's tracer gives every name its own copy of the object, so it cannot say which names share one.
    shared: language === "dart" ? [] : sharedGroups(endVars),
    printed: result.stdout ?? "",
    done: true,
    returned: null,
  });
  return frames;
}

/** The heading over a frame: where the program is and what happens next. */
export function frameTitle(f: WalkFrame, error: string | null): string {
  if (f.done) return error ? "Stopped with an error" : "Finished";
  const where = f.func ? ` (inside ${f.func}())` : "";
  if (f.returned !== null) return `${f.func}() hands back ${f.returned}`;
  return `About to run line ${f.line}${where}`;
}

/** One change as a sentence: "i: 1 → 2", "total is new: 0", "x is gone (its function ended)". */
export function changeText(c: WalkChange): string {
  if (c.how === "new") return `${c.name} = ${c.after}  (new)`;
  if (c.how === "gone") return `${c.name} is gone`;
  return `${c.name}: ${c.before} → ${c.after}`;
}

/** One shared group as a sentence: "a and b are the same list - a change through one shows in both". */
export function sharedText(g: { names: string[]; kind: string }): string {
  const names = g.names.length === 2 ? `${g.names[0]} and ${g.names[1]}` :
    `${g.names.slice(0, -1).join(", ")} and ${g.names[g.names.length - 1]}`;
  return `${names} are the same ${g.kind}: a change made through one shows in ${g.names.length === 2 ? "both" : "all of them"}.`;
}

/** The last line of an error trace: "ZeroDivisionError: division by zero". */
export function errorLine(error: string | null): string {
  if (!error) return "";
  const lines = error.trim().split(/\r?\n/).filter((l) => l.trim());
  return lines.length ? lines[lines.length - 1].trim() : "";
}
