"""Errors (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 55

DECK = Deck(
    id="js-errors",
    title="Errors",
    language="javascript",
    blurb="throw, try/catch/finally, the built-in error types, custom errors, re-throwing, cause, and errors in async code.",
    slides=(
        Slide(
            title="throw and catch",
            text="throw stops the current work and hands an error up to the nearest catch. Code after the throw does not run.",
            code=r"""function parseAge(text) {
  const age = Number(text);
  if (Number.isNaN(age) || age < 0) throw new Error(`Bad age: ${text}`);
  return age;
}
try {
  console.log(parseAge("40"));
  console.log(parseAge("ten"));
} catch (e) { console.log(e.message); }""",
            output="40\nBad age: ten",
            point="Throw when a function cannot do its job; catch where you can recover.",
        ),
        Slide(
            title="finally always runs",
            text="A finally block runs whether the try finished, threw, or returned. It is the place for clean-up such as closing a file or hiding a spinner.",
            code=r"""function f() {
  try {
    return "from try";
  } finally {
    console.log("finally ran");
  }
}
console.log(f());""",
            output="finally ran\nfrom try",
            point="finally runs even after a return.",
        ),
        Slide(
            title="The built-in error types",
            text="The error's name tells you what kind of mistake it was. TypeError: wrong kind of value. ReferenceError: a name that does not exist. RangeError: a number out of range.",
            code=r"""const tries = [
  () => null.x,
  () => notDefined,
  () => new Array(-1),
];
for (const t of tries) {
  try { t(); } catch (e) { console.log(e.name); }
}""",
            output="TypeError\nReferenceError\nRangeError",
            point="Read the error's name first: it narrows the search.",
        ),
        Slide(
            title="Reading an error message",
            text="The most common error in JavaScript: reading a field of undefined. The message names the field you tried to read, which tells you which value was missing.",
            code=r"""const user = undefined;
try {
  console.log(user.name);
} catch (e) {
  console.log(e.message);
}""",
            output="Cannot read properties of undefined (reading 'name')",
            point="\"reading 'name'\" means the thing before .name was undefined.",
        ),
        Slide(
            title="Your own error class",
            text="Extend Error to make a kind of error your code can recognise. Set name, and add any extra fields the catcher will need.",
            code=r"""class ValidationError extends Error {
  constructor(field) {
    super(`${field} is required`);
    this.name = "ValidationError";
    this.field = field;
  }
}
try { throw new ValidationError("email"); } catch (e) {
  console.log(e.name, e.message, e instanceof Error);
}""",
            output="ValidationError email is required true",
            point="A custom error class lets callers tell your errors apart.",
        ),
        Slide(
            title="Catch only what you handle",
            text="Check the error's type and deal with the ones you expect. Re-throw anything else so a real bug is not silently swallowed.",
            code=r"""function load() { throw new TypeError("bad input"); }
try {
  try { load(); } catch (e) {
    if (e instanceof RangeError) console.log("handled");
    else throw e;
  }
} catch (e) {
  console.log("outer got", e.name);
}""",
            output="outer got TypeError",
            point="Never catch an error just to hide it.",
        ),
        Slide(
            title="Wrapping with cause",
            text="When you catch a low-level error and throw a clearer one, pass the original as cause. The full story is kept for whoever debugs it.",
            code=r"""function save() {
  try {
    throw new Error("disk full");
  } catch (err) {
    throw new Error("save failed", { cause: err });
  }
}
try { save(); } catch (e) {
  console.log(e.message, "<-", e.cause.message);
}""",
            output="save failed <- disk full",
            point="{ cause } keeps the original error attached.",
        ),
        Slide(
            title="Throw Error objects, not strings",
            text="JavaScript lets you throw any value, but a string has no message, no name and no stack trace. Always throw an Error or a subclass.",
            code=r"""try {
  throw "oops";
} catch (e) {
  console.log(typeof e, e.message);
}""",
            output="string undefined",
            point="throw new Error(...) gives the catcher a stack trace.",
        ),
        Slide(
            title="Parsing untrusted text",
            text="JSON.parse throws on bad input. Wrapping it in a small helper turns that into a plain null. catch without (e) is fine when you do not need the error.",
            code=r"""function safeParse(text) {
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}
console.log(safeParse('{"a":1}'), safeParse("{oops"));""",
            output="{ a: 1 } null",
            point="Wrap risky parsing at the edge of your program.",
        ),
        Slide(
            title="Returning a result instead",
            text="For failures that are expected, returning { ok, value } or { ok, error } can be clearer than throwing. The caller cannot forget that it might fail.",
            code=r"""function divide(a, b) {
  if (b === 0) return { ok: false, error: "divide by zero" };
  return { ok: true, value: a / b };
}
console.log(divide(6, 3));
console.log(divide(1, 0));""",
            output="{ ok: true, value: 2 }\n{ ok: false, error: 'divide by zero' }",
            point="Throw for surprises; return a result for expected failures.",
        ),
        Slide(
            title="Errors in async functions",
            text="An error thrown inside an async function rejects its promise. await turns that rejection back into a throw, so a normal try / catch handles it.",
            code=r"""async function load() {
  throw new Error("offline");
}
try {
  await load();
} catch (e) {
  console.log("caught:", e.message);
}""",
            output="caught: offline",
            point="await + try/catch handles async errors like sync ones.",
        ),
        Slide(
            title="A missing await escapes",
            text="Without await, the try block finishes before the promise fails, so the catch never sees it. The error only arrives later, through .catch on the promise.",
            code=r"""async function load() {
  throw new Error("offline");
}
try {
  load().catch((e) => console.log("later:", e.message));
  console.log("try finished");
} catch {
  console.log("never printed");
}""",
            output="try finished\nlater: offline",
            point="Forget await and your try/catch catches nothing.",
        ),
    ),
)
