"""Object Types (TypeScript): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="ts-objects",
    title="Object Types",
    language="typescript",
    blurb="type and interface, optional and readonly fields, index signatures, extends, intersections and structural typing.",
    slides=(
        Slide(
            title="Describing an object",
            text="An object type lists each field and its type. The checker then knows exactly which fields exist, so it catches a typo like user.nmae.",
            code=r"""const user: { name: string; age: number } = { name: "Ada", age: 36 };
console.log(user.name.toUpperCase(), user.age + 1);""",
            output="ADA 37",
            point="An object type is a list of field: Type pairs.",
        ),
        Slide(
            title="Naming it with type",
            text="A type alias gives the shape a name, so it can be reused for parameters, return values and arrays.",
            code=r"""type User = { name: string; age: number };
function intro(u: User): string {
  return `${u.name} (${u.age})`;
}
const team: User[] = [{ name: "Ada", age: 36 }, { name: "Linus", age: 28 }];
console.log(team.map(intro));""",
            output="[ 'Ada (36)', 'Linus (28)' ]",
            point="Name a shape once with type, then use it everywhere.",
        ),
        Slide(
            title="interface",
            text="interface is another way to name an object shape. For plain objects the two are almost interchangeable; many teams use interface for objects and type for everything else.",
            code=r"""interface Point {
  x: number;
  y: number;
}
const p: Point = { x: 3, y: 4 };
console.log(Math.hypot(p.x, p.y));""",
            output="5",
            point="interface and type both name object shapes; pick one style per project.",
        ),
        Slide(
            title="Optional fields",
            text="A ? after a field's name means it may be missing. Its type then includes undefined, so the checker makes you handle that case before using it.",
            code=r"""interface Profile {
  name: string;
  bio?: string;
}
const a: Profile = { name: "Ada" };
const b: Profile = { name: "Linus", bio: "kernel" };
console.log(a.bio ?? "(no bio)", b.bio?.length);""",
            output="(no bio) 6",
            point="field?: T may be absent; read it with ?? or ?.",
        ),
        Slide(
            title="readonly fields",
            text="readonly stops a field being reassigned after the object is made. It is checked before running only: at run time it is an ordinary field.",
            code=r"""interface Config {
  readonly url: string;
  retries: number;
}
const cfg: Config = { url: "https://api.dev", retries: 3 };
cfg.retries = 5;
// cfg.url = "x";  would be refused: url is read-only
console.log(cfg);""",
            output="{ url: 'https://api.dev', retries: 5 }",
            point="readonly documents and enforces 'set once'.",
        ),
        Slide(
            title="Index signatures and Record",
            text="When the keys are not known ahead, such as a word count, describe them all at once. { [word: string]: number } and Record<string, number> mean the same.",
            code=r"""const counts: Record<string, number> = {};
for (const w of "a b a".split(" ")) {
  counts[w] = (counts[w] ?? 0) + 1;
}
console.log(counts);""",
            output="{ a: 2, b: 1 }",
            point="Record<K, V> types an object used as a dictionary.",
        ),
        Slide(
            title="Extending an interface",
            text="extends builds a new interface from an existing one plus extra fields. An Employee is then usable anywhere a Person is expected.",
            code=r"""interface Person {
  name: string;
}
interface Employee extends Person {
  role: string;
}
const e: Employee = { name: "Grace", role: "admiral" };
const hello = (p: Person) => `Hi ${p.name}`;
console.log(hello(e), e.role);""",
            output="Hi Grace admiral",
            point="extends adds fields; the result still fits the parent type.",
        ),
        Slide(
            title="Intersections with &",
            text="A & B is a type with every field of both. It is how type aliases combine shapes, much as interfaces use extends.",
            code=r"""type Named = { name: string };
type Timestamped = { createdAt: number };
type Note = Named & Timestamped & { body: string };
const n: Note = { name: "todo", createdAt: 0, body: "buy milk" };
console.log(Object.keys(n));""",
            output="[ 'name', 'createdAt', 'body' ]",
            point="A & B: must have everything from A and from B.",
        ),
        Slide(
            title="Structural typing",
            text="TypeScript compares shapes, not names. Any object with the right fields fits, even one built for a different type, so long as nothing is missing.",
            code=r"""interface HasLength {
  length: number;
}
const size = (x: HasLength) => x.length;
console.log(size("hello"), size([1, 2, 3]), size({ length: 9 }));""",
            output="5 3 9",
            point="If it has the right fields, it fits: types are about shape.",
        ),
        Slide(
            title="Excess property checks",
            text="Writing an object literal straight into a typed spot is checked for extra fields, which catches misspelt option names. Passing a variable is only checked for missing ones.",
            code=r"""interface Options {
  size: number;
  color?: string;
}
// paint({ size: 2, colour: "red" })  is refused: 'colour' is not in Options
const opts = { size: 2, colour: "red" };
const paint = (o: Options) => o.color ?? "default";
console.log(paint(opts));""",
            output="default",
            point="Pass options as a literal so typos in their names are caught.",
        ),
        Slide(
            title="Methods in a type",
            text="An object type can describe functions too, with their parameters and return types. Here a Counter promises both an inc method and a value field.",
            code=r"""interface Counter {
  value: number;
  inc(by?: number): void;
}
const c: Counter = {
  value: 0,
  inc(by = 1) { this.value += by; },
};
c.inc(); c.inc(5);
console.log(c.value);""",
            output="6",
            point="Object types describe behaviour as well as data.",
        ),
        Slide(
            title="Nested types",
            text="Fields can themselves be objects or arrays of objects. Naming the inner shapes keeps each type small and readable.",
            code=r"""type Item = { name: string; price: number };
type Order = { id: number; items: Item[]; paid: boolean };
const order: Order = {
  id: 7,
  items: [{ name: "pen", price: 2 }, { name: "pad", price: 5 }],
  paid: false,
};
const total = order.items.reduce((s, i) => s + i.price, 0);
console.log(order.id, total, order.paid);""",
            output="7 7 false",
            point="Build big types out of small, named ones.",
        ),
    ),
)
