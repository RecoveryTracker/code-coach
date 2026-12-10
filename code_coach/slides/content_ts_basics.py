"""TypeScript Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` with node, which erases the types and runs the JavaScript left behind."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="ts-basics",
    title="TypeScript Basics",
    language="typescript",
    blurb="What types add to JavaScript: annotations, inference, arrays and tuples, typed functions, any versus unknown.",
    slides=(
        Slide(
            title="JavaScript with types",
            text="TypeScript is JavaScript plus type annotations. A checker reads the types before the program runs; then they are erased, and plain JavaScript is what actually runs.",
            code=r"""const name: string = "Ada";
const age: number = 36;
console.log(`${name} is ${age}`);""",
            output="Ada is 36",
            point="Types are checked before running, then erased.",
        ),
        Slide(
            title="Why bother?",
            text="In plain JavaScript this bug only shows up when the line runs. With the parameter typed as number, the checker rejects the call with a string before anything runs.",
            code=r"""function double(n: number) {
  return n * 2;
}
console.log(double(21));
// double("21") is refused by the checker:
// Argument of type 'string' is not assignable to 'number'.""",
            output="42",
            point="The checker catches wrong-type calls before users ever see them.",
        ),
        Slide(
            title="Inference",
            text="You rarely need to write a type on a variable. TypeScript infers it from the value, and a const of a single value gets that exact literal as its type.",
            code=r"""let count = 0;          // inferred: number
const greeting = "hi";  // inferred: "hi"
count += 5;
console.log(count, typeof greeting);""",
            output="5 string",
            point="Annotate function parameters; let inference handle variables.",
        ),
        Slide(
            title="The primitive types",
            text="string, number, boolean, null and undefined are the everyday types. There is one number type for whole numbers and decimals alike, and bigint for huge whole numbers.",
            code=r"""const title: string = "Code Coach";
const price: number = 9.5;
const ready: boolean = true;
const big: bigint = 10n ** 20n;
console.log(title, price, ready, big);""",
            output="Code Coach 9.5 true 100000000000000000000n",
            point="Use lower-case string, number, boolean: never String or Number.",
        ),
        Slide(
            title="Arrays",
            text="number[] is an array of numbers. Every item must fit the type, so the checker knows what map and filter will be handed.",
            code=r"""const scores: number[] = [70, 85, 92];
const names: string[] = ["Ada", "Linus"];
const passed = scores.filter((s) => s >= 80);
console.log(passed, names.length);""",
            output="[ 85, 92 ] 2",
            point="Write T[] for an array of T.",
        ),
        Slide(
            title="Tuples",
            text="A tuple is an array of fixed length where each position has its own type. It suits small groups of values, such as a pair returned from a function.",
            code=r"""const point: [number, number] = [3, 4];
const entry: [string, number] = ["Ada", 36];
const [who, age] = entry;
console.log(point[0] + point[1], who, age);""",
            output="7 Ada 36",
            point="[string, number]: a pair with a type for each slot.",
        ),
        Slide(
            title="Typing functions",
            text="Annotate each parameter, and optionally the return type after the brackets. A declared return type makes the checker hold the body to its promise.",
            code=r"""function area(w: number, h: number): number {
  return w * h;
}
const greet = (name: string): string => `Hello, ${name}`;
console.log(area(3, 4), greet("Ada"));""",
            output="12 Hello, Ada",
            point="(param: Type): ReturnType",
        ),
        Slide(
            title="Optional and default parameters",
            text="A ? after a parameter's name makes it optional, and inside the function its type includes undefined. A default value makes it optional too.",
            code=r"""function label(name: string, title?: string) {
  return title ? `${title} ${name}` : name;
}
const pad = (s: string, width = 5) => s.padStart(width, ".");
console.log(label("Ada"), label("Ada", "Dr"));
console.log(pad("hi"));""",
            output="Ada Dr Ada\n...hi",
            point="name?: string means 'a string, or not given'.",
        ),
        Slide(
            title="void and functions as values",
            text="void is the return type of a function that returns nothing useful. A function type like (n: number) => void describes a callback.",
            code=r"""function log(msg: string): void {
  console.log(`[log] ${msg}`);
}
function each(xs: number[], fn: (n: number) => void) {
  for (const x of xs) fn(x);
}
each([1, 2], (n) => log(String(n)));""",
            output="[log] 1\n[log] 2",
            point="(n: number) => void is the type of a callback.",
        ),
        Slide(
            title="any switches checking off",
            text="any means 'do not check this'. Anything goes in and anything comes out, so mistakes slip straight through to run time.",
            code=r"""const data: any = "hello";
console.log(data.toUpperCase());
try {
  data.push(1);
} catch (e) {
  console.log((e as Error).name);
}""",
            output="HELLO\nTypeError",
            point="any is an escape hatch: every use is a hole in your safety net.",
        ),
        Slide(
            title="unknown is the safe any",
            text="unknown also accepts any value, but you cannot use it until you have checked what it is. That forces the check that any lets you skip.",
            code=r"""function describe(x: unknown): string {
  if (typeof x === "string") return `text of length ${x.length}`;
  if (typeof x === "number") return `number ${x.toFixed(1)}`;
  return "something else";
}
console.log(describe("abc"));
console.log(describe(2));
console.log(describe(null));""",
            output="text of length 3\nnumber 2.0\nsomething else",
            point="Prefer unknown to any for values you have not checked yet.",
        ),
        Slide(
            title="Types vanish at run time",
            text="The types are gone once the program runs, so they cannot check data that arrives later, like JSON from a server. Check that data with real code.",
            code=r"""type User = { name: string; age: number };
const user = JSON.parse('{"name": "Ada"}') as User;
console.log(user.age);
console.log(typeof user.age === "number" ? "valid" : "missing age");""",
            output="undefined\nmissing age",
            point="`as` is a promise to the checker, not a check: validate outside data.",
        ),
    ),
)
