"""Unions and Narrowing (TypeScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="ts-unions",
    title="Unions and Narrowing",
    language="typescript",
    blurb="A | B, literal types, narrowing with typeof, in and instanceof, discriminated unions, never, as const and type guards.",
    slides=(
        Slide(
            title="Union types",
            text="string | number means 'either a string or a number'. Before using it, you have to find out which one you were given.",
            code=r"""function show(id: string | number): string {
  return typeof id === "number" ? `#${id.toFixed(0)}` : id.toUpperCase();
}
console.log(show(42), show("ab"));""",
            output="#42 AB",
            point="A | B is 'one of these'; check which before using it.",
        ),
        Slide(
            title="Narrowing with typeof",
            text="After an if that checks typeof, the checker knows the narrower type inside that branch, and the remaining type in the code after it.",
            code=r"""function len(x: string | string[]): number {
  if (typeof x === "string") {
    return x.length;           // here x: string
  }
  return x.join("").length;    // here x: string[]
}
console.log(len("abc"), len(["ab", "cd"]));""",
            output="3 4",
            point="Each check narrows the type for the code it guards.",
        ),
        Slide(
            title="Literal types",
            text="A type can be one exact value. A union of string literals lists every allowed value, which the checker enforces and your editor auto-completes.",
            code=r"""type Size = "s" | "m" | "l";
const price = (size: Size): number => (size === "s" ? 2 : size === "m" ? 3 : 4);
console.log(price("m"));
// price("xl") is refused: '"xl"' is not assignable to 'Size'""",
            output="3",
            point="Literal unions replace magic strings with a checked list.",
        ),
        Slide(
            title="null in the type",
            text="Under strict mode a value that might be null must say so with | null, and you must rule null out before use. This removes a whole class of crashes.",
            code=r"""function first(xs: string[]): string | null {
  return xs.length ? xs[0] : null;
}
const f = first([]);
console.log(f === null ? "empty" : f.toUpperCase());
console.log(first(["ada"])?.toUpperCase());""",
            output="empty\nADA",
            point="If it can be null, the type says | null, and you must check.",
        ),
        Slide(
            title="Narrowing with in",
            text="When union members are objects with different fields, 'field' in obj tells them apart.",
            code=r"""type Fish = { swim: () => string };
type Bird = { fly: () => string };
function move(a: Fish | Bird): string {
  return "swim" in a ? a.swim() : a.fly();
}
console.log(move({ swim: () => "splash" }), move({ fly: () => "flap" }));""",
            output="splash flap",
            point="'key' in obj narrows between object shapes.",
        ),
        Slide(
            title="Narrowing with instanceof",
            text="For values made by classes, instanceof narrows to that class. It is the usual way to handle an error in a catch block, whose type is unknown.",
            code=r"""function message(e: unknown): string {
  if (e instanceof Error) return e.message;
  return String(e);
}
try { JSON.parse("{"); } catch (e) {
  console.log(message(e).startsWith("Expected"));
}
console.log(message("plain"));""",
            output="true\nplain",
            point="In catch, narrow the unknown error with instanceof Error.",
        ),
        Slide(
            title="Discriminated unions",
            text="Give each member a shared literal field such as kind. Checking that one field narrows the whole object, which makes this the standard way to model 'one of several things'.",
            code=r"""type Shape =
  | { kind: "circle"; r: number }
  | { kind: "rect"; w: number; h: number };
function area(s: Shape): number {
  return s.kind === "circle" ? Math.PI * s.r ** 2 : s.w * s.h;
}
console.log(area({ kind: "rect", w: 2, h: 3 }));
console.log(area({ kind: "circle", r: 1 }).toFixed(2));""",
            output="6\n3.14",
            point="A shared kind field lets one check narrow the whole object.",
        ),
        Slide(
            title="Exhaustive switches with never",
            text="never is the type with no values. Assigning to it in the default case means that if someone adds a new kind and forgets this switch, the checker refuses to compile.",
            code=r"""type Status = "idle" | "loading" | "done";
function icon(s: Status): string {
  switch (s) {
    case "idle": return "-";
    case "loading": return "...";
    case "done": return "ok";
    default: { const missed: never = s; return missed; }
  }
}
console.log(["idle", "done"].map((s) => icon(s as Status)));""",
            output="[ '-', 'ok' ]",
            point="const x: never = value turns a forgotten case into an error.",
        ),
        Slide(
            title="as const",
            text="as const makes a value deeply read-only and keeps its exact literals. Pairing it with typeof and indexing derives a union type from a list, so the two never drift apart.",
            code=r"""const ROLES = ["admin", "editor", "viewer"] as const;
type Role = (typeof ROLES)[number];   // "admin" | "editor" | "viewer"
const isRole = (x: string): x is Role => (ROLES as readonly string[]).includes(x);
console.log(isRole("editor"), isRole("owner"));""",
            output="true false",
            point="Derive types from constant data with as const.",
        ),
        Slide(
            title="Type guard functions",
            text="A return type of x is T means 'if I return true, x is a T'. That lets a reusable check narrow a value everywhere it is used, including inside filter.",
            code=r"""type User = { name: string };
function isUser(x: unknown): x is User {
  return typeof x === "object" && x !== null && typeof (x as User).name === "string";
}
const raw: unknown[] = [{ name: "Ada" }, 42, { name: "Linus" }, null];
const users = raw.filter(isUser);
console.log(users.map((u) => u.name));""",
            output="[ 'Ada', 'Linus' ]",
            point="x is T turns a boolean check into a narrowing one.",
        ),
        Slide(
            title="Truthiness narrowing pitfall",
            text="if (x) narrows away null and undefined, but it also throws out 0 and the empty string. When those are valid values, compare with null instead.",
            code=r"""function fmt(n: number | null): string {
  if (n) return `n=${n}`;
  return "missing";
}
const fmt2 = (n: number | null) => (n != null ? `n=${n}` : "missing");
console.log(fmt(0), fmt2(0), fmt2(null));""",
            output="missing n=0 missing",
            point="Use != null, not truthiness, when 0 or '' are real values.",
        ),
        Slide(
            title="Narrowing with assignment",
            text="A let declared as a union is narrowed to whatever was last assigned. Assigning again widens it back to the declared union.",
            code=r"""let value: string | number = "start";
console.log(value.length);   // value: string here
value = 10;
console.log(value.toFixed(1)); // value: number here""",
            output="5\n10.0",
            point="The checker tracks the type through each assignment.",
        ),
    ),
)
