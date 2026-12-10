"""Senior Patterns (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 80

DECK = Deck(
    id="js-patterns",
    title="Senior Patterns",
    language="javascript",
    blurb="pipe, dependency injection, immutable updates, deep copies, debounce, lookup tables, Set-based speed-ups, "
    "validation, escaping, tests and measuring work.",
    slides=(
        Slide(
            title="pipe: small steps in order",
            text="pipe joins small one-job functions into one, run left to right. Each step can be read and tested alone.",
            code=r"""const pipe = (...fns) => (x) => fns.reduce((v, f) => f(v), x);
const slugify = pipe(
  (s) => s.trim(),
  (s) => s.toLowerCase(),
  (s) => s.replaceAll(" ", "-"),
);
console.log(slugify("  Hello World "));""",
            output="hello-world",
            point="Compose small functions instead of writing one big one.",
        ),
        Slide(
            title="Pass dependencies in",
            text="Code that reaches for the real clock, network or database is hard to test. Pass those in as arguments, and a test can hand over a fake.",
            code=r"""function makeGreeter(clock) {
  return (name) => {
    const part = clock().getHours() < 12 ? "morning" : "evening";
    return `Good ${part}, ${name}`;
  };
}
const fakeClock = () => new Date(2026, 0, 1, 9);
console.log(makeGreeter(fakeClock)("Ada"));""",
            output="Good morning, Ada",
            point="Inject the clock, the API client and the database.",
        ),
        Slide(
            title="Immutable nested updates",
            text="To change one deep field without mutating, copy each level on the path down to it. Everything off that path is shared, which is cheap and safe.",
            code=r"""const state = { user: { name: "Ada", prefs: { theme: "light" } }, items: [1] };
const next = {
  ...state,
  user: { ...state.user, prefs: { ...state.user.prefs, theme: "dark" } },
};
console.log(state.user.prefs.theme, next.user.prefs.theme);
console.log(next.items === state.items);""",
            output="light dark\ntrue",
            point="Copy the path you change; share the rest.",
        ),
        Slide(
            title="Shallow and deep copies",
            text="Spread copies only the top level, so nested objects are still shared. structuredClone copies all the way down.",
            code=r"""const a = { n: { deep: 1 } };
const shallow = { ...a };
const deep = structuredClone(a);
a.n.deep = 2;
console.log(shallow.n.deep, deep.n.deep);""",
            output="2 1",
            point="Spread is shallow; structuredClone is deep.",
        ),
        Slide(
            title="freeze is shallow too",
            text="Object.freeze locks only the object's own fields. An object stored inside it can still be changed unless you freeze that as well.",
            code=r"""const cfg = Object.freeze({ api: { url: "a" } });
cfg.api.url = "b";
console.log(cfg.api.url);
console.log(Object.isFrozen(cfg), Object.isFrozen(cfg.api));""",
            output="b\ntrue false",
            point="Freezing the outside does not freeze the inside.",
        ),
        Slide(
            title="Debounce",
            text="Typing fires an event per key. Debounce waits until the calls stop for a moment and then runs once, with the latest value, so the server sees one search instead of three.",
            code=r"""function debounce(fn, ms) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}
const search = debounce((q) => console.log("search:", q), 20);
search("j"); search("ja"); search("jav");""",
            output="search: jav",
            point="Debounce bursty events: typing, resizing, scrolling.",
        ),
        Slide(
            title="Lookup tables beat if chains",
            text="An object of functions replaces a long if/else or switch. Adding a case is one line, and an unknown key is easy to handle.",
            code=r"""const ops = {
  add: (a, b) => a + b,
  mul: (a, b) => a * b,
};
const run = (op, a, b) => ops[op]?.(a, b) ?? `unknown op ${op}`;
console.log(run("add", 2, 3), run("mul", 2, 3));
console.log(run("pow", 2, 3));""",
            output="5 6\nunknown op pow",
            point="Map names to functions instead of branching on them.",
        ),
        Slide(
            title="Trade a loop for a Set",
            text="Checking every pair of numbers takes n times n steps. Remembering what you have seen in a Set finds a matching pair in a single pass.",
            code=r"""function pairSum(nums, target) {
  const seen = new Set();
  for (const n of nums) {
    if (seen.has(target - n)) return [target - n, n];
    seen.add(n);
  }
  return null;
}
console.log(pairSum([3, 8, 4, 5], 9), pairSum([1, 2], 9));""",
            output="[ 4, 5 ] null",
            point="A Set or Map often turns O(n²) into O(n).",
        ),
        Slide(
            title="Validate at the boundary",
            text="Data from a form, a file or an API can be anything. Check it once where it enters, keep only the fields you expect, and trust it from then on.",
            code=r"""function parseUser(raw) {
  if (typeof raw?.name !== "string" || !Number.isInteger(raw.age)) {
    throw new TypeError("invalid user");
  }
  return { name: raw.name, age: raw.age };
}
try { parseUser({ name: "Ada", age: "36" }); } catch (e) { console.log(e.message); }
console.log(parseUser({ name: "Ada", age: 36, admin: true }));""",
            output="invalid user\n{ name: 'Ada', age: 36 }",
            point="Parse, don't trust: unknown fields are dropped at the door.",
        ),
        Slide(
            title="Escape before inserting HTML",
            text="User text put into a page as HTML can run as script, which is called XSS. Escaping the five special characters makes it display as plain text instead.",
            code=r"""const map = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => map[c]);
console.log(escapeHtml('<img onerror="alert(1)">'));""",
            output="&lt;img onerror=&quot;alert(1)&quot;&gt;",
            point="Never put user text into innerHTML unescaped.",
        ),
        Slide(
            title="Tests with node:assert",
            text="Node ships an assert module, so a quick test needs no library. A failing check throws an AssertionError that names what differed.",
            code=r"""import assert from "node:assert/strict";
const total = (xs) => xs.reduce((s, x) => s + x, 0);
assert.equal(total([1, 2, 3]), 6);
assert.equal(total([]), 0);
try { assert.equal(total([1]), 2); } catch (e) { console.log(e.name); }
console.log("checks done");""",
            output="AssertionError\nchecks done",
            point="Test the edge cases: empty, one item, many.",
        ),
        Slide(
            title="Measure the work",
            text="Count what your code actually does before optimising. Plain recursive Fibonacci makes thousands of calls; with a memo the same answer takes a few dozen.",
            code=r"""let calls = 0, calls2 = 0;
const slow = (n) => { calls++; return n < 2 ? n : slow(n - 1) + slow(n - 2); };
const memo = new Map();
const fast = (n) => {
  calls2++;
  if (n < 2) return n;
  if (!memo.has(n)) memo.set(n, fast(n - 1) + fast(n - 2));
  return memo.get(n);
};
console.log(slow(20), calls, "|", fast(20), calls2);""",
            output="6765 21891 | 6765 39",
            point="Measure first, then fix the part that is actually slow.",
        ),
    ),
)
