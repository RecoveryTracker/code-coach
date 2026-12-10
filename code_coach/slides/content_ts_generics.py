"""Generics (TypeScript): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="ts-generics",
    title="Generics",
    language="typescript",
    blurb="Type parameters, inference, constraints with extends, keyof, generic types and classes, defaults, Map, Set and Promise.",
    slides=(
        Slide(
            title="The problem generics solve",
            text="A function typed with any loses track of what came in. A type parameter T says 'whatever type you pass, you get the same type back'.",
            code=r"""function firstAny(xs: any[]): any { return xs[0]; }
function first<T>(xs: T[]): T | undefined { return xs[0]; }
const a = firstAny([1, 2]);   // a: any
const b = first([1, 2]);      // b: number | undefined
const c = first(["x"]);       // c: string | undefined
console.log(a, b, c);""",
            output="1 1 x",
            point="<T> carries the caller's type through the function.",
        ),
        Slide(
            title="Inference picks T",
            text="You rarely write the type argument yourself: TypeScript infers it from what you pass. You can still spell it out with angle brackets when inference needs help.",
            code=r"""function pair<A, B>(a: A, b: B): [A, B] {
  return [a, b];
}
const p = pair("age", 36);             // [string, number]
const q = pair<string, string>("a", "b");
console.log(p, q);""",
            output="[ 'age', 36 ] [ 'a', 'b' ]",
            point="Let T be inferred; write <T> only when you must.",
        ),
        Slide(
            title="Constraints with extends",
            text="T extends Something limits what T may be, which in turn lets the function use those fields. Here T must at least have a length.",
            code=r"""function longest<T extends { length: number }>(a: T, b: T): T {
  return b.length > a.length ? b : a;
}
console.log(longest("hi", "hello"));
console.log(longest([1, 2, 3], [4]));
// longest(10, 20) is refused: number has no length""",
            output="hello\n[ 1, 2, 3 ]",
            point="extends in <> means 'at least this shape'.",
        ),
        Slide(
            title="keyof",
            text="keyof T is the union of T's field names. With K extends keyof T, a function can only be called with real field names, and the result has that field's exact type.",
            code=r"""type User = { name: string; age: number };
function get<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}
const u: User = { name: "Ada", age: 36 };
console.log(get(u, "name"), get(u, "age") + 1);
// get(u, "email") is refused: not a key of User""",
            output="Ada 37",
            point="K extends keyof T: only real field names allowed.",
        ),
        Slide(
            title="Generic types",
            text="Type aliases and interfaces can take parameters too. One Page<T> describes a page of users, of orders, or of anything else.",
            code=r"""type Page<T> = { items: T[]; next: number | null };
const users: Page<string> = { items: ["Ada", "Linus"], next: 2 };
const nums: Page<number> = { items: [1, 2, 3], next: null };
console.log(users.items.length, nums.next);""",
            output="2 null",
            point="A generic type is a shape with a blank to fill in.",
        ),
        Slide(
            title="A generic class",
            text="A class can take a type parameter, fixed when you construct it. Every method then works with that type.",
            code=r"""class Stack<T> {
  #items: T[] = [];
  push(x: T): void { this.#items.push(x); }
  pop(): T | undefined { return this.#items.pop(); }
  get size(): number { return this.#items.length; }
}
const s = new Stack<number>();
s.push(1); s.push(2);
console.log(s.pop(), s.size);""",
            output="2 1",
            point="new Stack<number>() makes a stack that only holds numbers.",
        ),
        Slide(
            title="Map and Set are generic",
            text="The built-in collections take type parameters. A Map<string, number> refuses a wrong key or value type and hands back the right type from get.",
            code=r"""const ages = new Map<string, number>();
ages.set("Ada", 36).set("Linus", 28);
const tags = new Set<string>(["ts", "js", "ts"]);
console.log(ages.get("Ada"), ages.get("Bob"), tags.size);""",
            output="36 undefined 2",
            point="Map<K, V>.get returns V | undefined: the key may be missing.",
        ),
        Slide(
            title="Promise<T>",
            text="An async function returning T has the type Promise<T>, and await gives the T back. The checker follows the value through the waiting.",
            code=r"""async function loadAge(name: string): Promise<number> {
  return name.length * 10;
}
const age = await loadAge("Ada");   // age: number
console.log(age + 1);""",
            output="31",
            point="async functions return Promise<T>; await unwraps it.",
        ),
        Slide(
            title="Default type parameters",
            text="A type parameter can have a default, used when nothing is given or inferred. It keeps simple uses short.",
            code=r"""type Result<T, E = string> =
  | { ok: true; value: T }
  | { ok: false; error: E };
const good: Result<number> = { ok: true, value: 1 };
const bad: Result<number> = { ok: false, error: "nope" };
console.log(good, bad);""",
            output="{ ok: true, value: 1 } { ok: false, error: 'nope' }",
            point="<T, E = string>: E is string unless you say otherwise.",
        ),
        Slide(
            title="Generic higher-order functions",
            text="Generics shine in helpers that take functions. This map works on any item type and returns whatever the callback produces.",
            code=r"""function mapAll<T, U>(xs: T[], fn: (x: T) => U): U[] {
  const out: U[] = [];
  for (const x of xs) out.push(fn(x));
  return out;
}
const lens = mapAll(["a", "bcd"], (s) => s.length);   // number[]
console.log(lens);""",
            output="[ 1, 3 ]",
            point="T in, U out: the callback decides the result type.",
        ),
        Slide(
            title="groupBy, fully typed",
            text="A typed helper documents itself. K extends string limits keys to strings, and the result's type is spelled out for every caller.",
            code=r"""function groupBy<T, K extends string>(xs: T[], key: (x: T) => K): Record<K, T[]> {
  const out = {} as Record<K, T[]>;
  for (const x of xs) (out[key(x)] ??= []).push(x);
  return out;
}
const words = ["apple", "avocado", "banana"];
console.log(groupBy(words, (w) => w[0]));""",
            output="{ a: [ 'apple', 'avocado' ], b: [ 'banana' ] }",
            point="Good generic signatures read like documentation.",
        ),
        Slide(
            title="Do not over-generify",
            text="A type parameter used only once adds nothing. If T appears in just one place, a plain type or unknown says the same thing more simply.",
            code=r"""// Needless: T is used once, so it links nothing together
function logIt<T>(x: T): void { console.log(x); }
// Same meaning, simpler
function logIt2(x: unknown): void { console.log(x); }
logIt(1);
logIt2("one");""",
            output="1\none",
            point="Use a type parameter only when it links two or more places.",
        ),
    ),
)
