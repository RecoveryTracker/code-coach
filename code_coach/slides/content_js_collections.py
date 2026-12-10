"""Maps, Sets and Generators (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 75

DECK = Deck(
    id="js-collections",
    title="Maps, Sets and Generators",
    language="javascript",
    blurb="Set for uniqueness and fast lookups, set operations, Map with any key, counting, iterators, generators and Symbol.iterator.",
    slides=(
        Slide(
            title="Set: unique values",
            text="A Set holds each value at most once. has answers instantly however big the set is. Spreading a Set back into an array removes duplicates.",
            code=r"""const s = new Set([1, 2, 2, 3]);
console.log(s.size, s.has(2));
console.log([...new Set("banana")].join(""));""",
            output="3 true\nban",
            point="new Set(arr) drops duplicates.",
        ),
        Slide(
            title="Set operations",
            text="Sets have built-in methods for the classic operations: union is everything in either, intersection is what both share, and difference is what only the first has.",
            code=r"""const a = new Set([1, 2, 3]);
const b = new Set([2, 3, 4]);
console.log(a.union(b));
console.log(a.intersection(b));
console.log(a.difference(b));""",
            output="Set(4) { 1, 2, 3, 4 }\nSet(2) { 2, 3 }\nSet(1) { 1 }",
            point="union, intersection and difference come with every Set.",
        ),
        Slide(
            title="Fast lookups with a Set",
            text="includes on an array checks every item, one by one. Turning the list you check against into a Set makes each check instant, which matters when both lists are long.",
            code=r"""const banned = new Set(["bob", "eve"]);
const users = ["ann", "bob", "cy", "eve"];
console.log(users.filter((u) => !banned.has(u)));""",
            output="[ 'ann', 'cy' ]",
            point="Checking membership in a loop? Use a Set.",
        ),
        Slide(
            title="Map basics",
            text="A Map stores key and value pairs, like an object, but with methods made for the job: set, get, has, delete and size. set returns the Map, so calls chain.",
            code=r"""const m = new Map();
m.set("a", 1).set("b", 2);
console.log(m.get("a"), m.size, m.has("z"));
console.log(m);""",
            output="1 2 false\nMap(2) { 'a' => 1, 'b' => 2 }",
            point="Map: a real dictionary with a size and clear methods.",
        ),
        Slide(
            title="Any value can be a Map key",
            text="Object keys are always turned into strings, so two objects used as keys collide. A Map keeps the actual object as its key.",
            code=r"""const el = { id: 1 };
const visits = new Map([[el, 3]]);
console.log(visits.get(el));
const obj = {};
obj[el] = "x";
console.log(Object.keys(obj));""",
            output="3\n[ '[object Object]' ]",
            point="Need objects as keys? Use a Map.",
        ),
        Slide(
            title="Maps keep insertion order",
            text="A Map is looped over in the order its keys were added. for...of gives [key, value] pairs, and keys() and values() give one side.",
            code=r"""const m = new Map([["z", 1], ["a", 2]]);
for (const [k, v] of m) console.log(k, v);
console.log([...m.keys()]);""",
            output="z 1\na 2\n[ 'z', 'a' ]",
            point="Map iteration order is the order you added keys.",
        ),
        Slide(
            title="Counting with a Map",
            text="get with ?? 0 starts a missing count at zero. This is the standard way to count words, votes or anything else.",
            code=r"""const words = "the cat the hat".split(" ");
const counts = new Map();
for (const w of words) counts.set(w, (counts.get(w) ?? 0) + 1);
console.log(counts);""",
            output="Map(3) { 'the' => 2, 'cat' => 1, 'hat' => 1 }",
            point="counts.set(k, (counts.get(k) ?? 0) + 1) counts anything.",
        ),
        Slide(
            title="Converting Map and object",
            text="Object.fromEntries turns a Map into a plain object, for example to send as JSON. new Map(Object.entries(obj)) goes the other way.",
            code=r"""const m = new Map([["the", 2], ["cat", 1]]);
console.log(Object.fromEntries(m));
console.log(new Map(Object.entries({ x: 1 })));""",
            output="{ the: 2, cat: 1 }\nMap(1) { 'x' => 1 }",
            point="entries are the bridge between Maps and objects.",
        ),
        Slide(
            title="The iterator protocol",
            text="for...of works by asking an object for an iterator and calling next() until done is true. You can drive one by hand to see it.",
            code=r"""const it = [10, 20][Symbol.iterator]();
console.log(it.next());
console.log(it.next());
console.log(it.next());""",
            output="{ value: 10, done: false }\n{ value: 20, done: false }\n{ value: undefined, done: true }",
            point="Anything with next() returning { value, done } can be looped over.",
        ),
        Slide(
            title="Generators",
            text="A function* can yield values one at a time. Each next() runs it up to the following yield and pauses it there.",
            code=r"""function* count() {
  yield 1;
  yield 2;
  yield 3;
}
console.log([...count()]);
const g = count();
console.log(g.next().value, g.next().value);""",
            output="[ 1, 2, 3 ]\n1 2",
            point="A generator pauses at each yield until asked for more.",
        ),
        Slide(
            title="Lazy and endless",
            text="Because a generator only works when asked, it can describe an endless sequence. take stops after k values, so only those are ever made.",
            code=r"""function* naturals() {
  let n = 1;
  while (true) yield n++;
}
function* take(it, k) {
  for (const x of it) { if (k-- <= 0) return; yield x; }
}
console.log([...take(naturals(), 5)]);""",
            output="[ 1, 2, 3, 4, 5 ]",
            point="Generators compute values only when they are needed.",
        ),
        Slide(
            title="Making your own iterable",
            text="Give a class a *[Symbol.iterator] generator method, and for...of and spread work on its objects like on any array.",
            code=r"""class Range {
  constructor(a, b) { this.a = a; this.b = b; }
  *[Symbol.iterator]() {
    for (let i = this.a; i <= this.b; i++) yield i;
  }
}
console.log([...new Range(3, 6)]);
for (const n of new Range(1, 2)) console.log(n);""",
            output="[ 3, 4, 5, 6 ]\n1\n2",
            point="Symbol.iterator makes your own objects loopable.",
        ),
    ),
)
