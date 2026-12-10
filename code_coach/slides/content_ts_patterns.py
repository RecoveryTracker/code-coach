"""TypeScript Patterns: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="ts-patterns",
    title="Senior TypeScript Patterns",
    language="typescript",
    blurb="Classes and implements, abstract bases, Result types, branded IDs, parsing unknown input, assertion functions, "
    "overloads, unions instead of enums, and type-safe events.",
    slides=(
        Slide(
            title="Classes that implement",
            text="implements makes the checker confirm a class provides everything an interface demands. Code can then depend on the interface and accept any class that fits.",
            code=r"""interface Store {
  get(key: string): string | undefined;
  set(key: string, v: string): void;
}
class MemoryStore implements Store {
  #data = new Map<string, string>();
  get(key: string) { return this.#data.get(key); }
  set(key: string, v: string) { this.#data.set(key, v); }
}
const s: Store = new MemoryStore(); s.set("a", "1"); console.log(s.get("a"), s.get("b"));""",
            output="1 undefined",
            point="Depend on the interface; swap in any class that implements it.",
        ),
        Slide(
            title="private and protected",
            text="TypeScript's private and protected are checked only before running. JavaScript's # fields are private for real, even at run time.",
            code=r"""class Account {
  private owner = "Ada";     // checked only by TypeScript
  #balance = 50;             // private at run time too
  report() { return `${this.owner}: ${this.#balance}`; }
}
const a = new Account();
console.log(a.report());
console.log(Object.keys(a));""",
            output="Ada: 50\n[ 'owner' ]",
            point="For real privacy use #fields; private is a compile-time promise.",
        ),
        Slide(
            title="Abstract base classes",
            text="An abstract class cannot be made directly. It shares code with its subclasses and lists abstract methods each one must fill in.",
            code=r"""abstract class Shape {
  abstract area(): number;
  describe() { return `${this.constructor.name} of area ${this.area()}`; }
}
class Square extends Shape {
  readonly side: number;
  constructor(side: number) { super(); this.side = side; }
  area() { return this.side ** 2; }
}
console.log(new Square(3).describe());""",
            output="Square of area 9",
            point="abstract: a shared template with blanks subclasses must fill.",
        ),
        Slide(
            title="A Result type",
            text="Errors you expect, like bad input, can be part of the return type. The caller must check ok before reaching the value, so the failure cannot be ignored.",
            code=r"""type Result<T> = { ok: true; value: T } | { ok: false; error: string };
function parsePort(s: string): Result<number> {
  const n = Number(s);
  return Number.isInteger(n) && n > 0 && n < 65536
    ? { ok: true, value: n }
    : { ok: false, error: `bad port: ${s}` };
}
for (const s of ["8080", "http"]) {
  const r = parsePort(s); console.log(r.ok ? r.value : r.error);
}""",
            output="8080\nbad port: http",
            point="Put expected failures in the type, so callers must handle them.",
        ),
        Slide(
            title="Branded types",
            text="Two numbers with different meanings, such as a user ID and an order ID, are both just number. A brand makes them different types, so they cannot be swapped by mistake.",
            code=r"""type UserId = number & { readonly __brand: "UserId" };
type OrderId = number & { readonly __brand: "OrderId" };
const userId = (n: number) => n as UserId;
function loadUser(id: UserId) { return `user ${id}`; }
const u = userId(7);
const o = 7 as OrderId;
console.log(loadUser(u));
// loadUser(o) is refused: OrderId is not a UserId""",
            output="user 7",
            point="Brand IDs so the checker catches swapped arguments.",
        ),
        Slide(
            title="Parse, do not trust",
            text="Outside data arrives as unknown. One function checks it field by field and returns a typed value, so everything after it can trust the type.",
            code=r"""type User = { name: string; age: number };
function parseUser(x: unknown): User {
  if (typeof x !== "object" || x === null) throw new TypeError("not an object");
  const o = x as Record<string, unknown>;
  if (typeof o.name !== "string" || typeof o.age !== "number") throw new TypeError("bad fields");
  return { name: o.name, age: o.age };
}
console.log(parseUser(JSON.parse('{"name":"Ada","age":36,"extra":1}')));
try { parseUser(JSON.parse('{"name":"Ada"}')); } catch (e) { console.log((e as Error).message); }""",
            output="{ name: 'Ada', age: 36 }\nbad fields",
            point="Turn unknown into a typed value at the boundary, once.",
        ),
        Slide(
            title="Assertion functions",
            text="asserts x is T says 'if this function returns at all, x is a T'. It narrows like a type guard but throws instead of returning false.",
            code=r"""function assertString(x: unknown, name: string): asserts x is string {
  if (typeof x !== "string") throw new TypeError(`${name} must be a string`);
}
const input: unknown = "hello";
assertString(input, "input");
console.log(input.toUpperCase());   // input: string from here on""",
            output="HELLO",
            point="asserts x is T: narrow by throwing on bad input.",
        ),
        Slide(
            title="Function overloads",
            text="Overload signatures give different return types for different arguments. Callers see the precise signatures; one implementation handles them all.",
            code=r"""function parse(x: string): number;
function parse(x: string[]): number[];
function parse(x: string | string[]): number | number[] {
  return Array.isArray(x) ? x.map(Number) : Number(x);
}
const one = parse("5");          // number
const many = parse(["1", "2"]);  // number[]
console.log(one + 1, many);""",
            output="6 [ 1, 2 ]",
            point="Overloads tie each input type to its output type.",
        ),
        Slide(
            title="Unions instead of enums",
            text="Many teams avoid enum because it produces run-time code. A const object with as const gives named values and a union type, with plain JavaScript underneath.",
            code=r"""const Color = { Red: "red", Green: "green" } as const;
type Color = (typeof Color)[keyof typeof Color];   // "red" | "green"
function paint(c: Color) { return `painting ${c}`; }
console.log(paint(Color.Green), paint("red"));""",
            output="painting green painting red",
            point="An as const object plus a derived union replaces most enums.",
        ),
        Slide(
            title="Type-safe events",
            text="A map from event name to payload type lets one generic emitter check both. Subscribing to 'login' hands the listener exactly a login payload.",
            code=r"""type Events = { login: { user: string }; logout: { reason: string } };
type Listener<T> = (payload: T) => void;
const listeners: { [E in keyof Events]: Listener<Events[E]>[] } = { login: [], logout: [] };
function on<E extends keyof Events>(e: E, fn: Listener<Events[E]>) { listeners[e].push(fn); }
function emit<E extends keyof Events>(e: E, p: Events[E]) { listeners[e].forEach((fn) => fn(p)); }
on("login", (p) => console.log("hello", p.user));
emit("login", { user: "Ada" });
// emit("login", { reason: "x" }) is refused: wrong payload""",
            output="hello Ada",
            point="A name-to-payload map makes every event checked.",
        ),
        Slide(
            title="readonly arrays in APIs",
            text="Accept readonly T[] when you only read the array. Callers then know you will not change their data, and the checker stops you from doing so by accident.",
            code=r"""function total(prices: readonly number[]): number {
  // prices.push(0) would be refused
  return prices.reduce((s, p) => s + p, 0);
}
const cart = [3, 4];
console.log(total(cart), cart);""",
            output="7 [ 3, 4 ]",
            point="readonly parameters promise callers you will not mutate.",
        ),
        Slide(
            title="Strict mode settings",
            text="Turn on strict, and also noUncheckedIndexedAccess: then arr[i] is typed T | undefined, which catches out-of-range reads.",
            code=r"""// tsconfig.json: "strict": true, "noUncheckedIndexedAccess": true
const names = ["Ada", "Linus"];
const third = names[2];             // string | undefined with the flag
console.log(third ?? "(nobody)");
console.log(third?.length);""",
            output="(nobody)\nundefined",
            point="strict plus noUncheckedIndexedAccess catch the most bugs.",
        ),
    ),
)
