"""Array Methods (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="js-array-methods",
    title="Array Methods",
    language="javascript",
    blurb="map, filter, reduce, chaining, find, some and every, sorting records, toSorted, flat, forEach and groupBy.",
    slides=(
        Slide(
            title="map: transform each item",
            text="map calls your function on every item and collects the results in a new array of the same length. The original array is not changed.",
            code=r"""const nums = [1, 2, 3];
console.log(nums.map((n) => n * 10));
const users = [{ name: "Ada" }, { name: "Linus" }];
console.log(users.map((u) => u.name));
console.log(nums);""",
            output="[ 10, 20, 30 ]\n[ 'Ada', 'Linus' ]\n[ 1, 2, 3 ]",
            point="map: same number of items, each one transformed.",
        ),
        Slide(
            title="filter: keep what passes",
            text="filter keeps the items for which your function returns something truthy, and drops the rest. The result can be shorter, or even empty.",
            code=r"""const nums = [5, 12, 8, 20];
console.log(nums.filter((n) => n > 9));
const words = ["cat", "horse", "dog"];
console.log(words.filter((w) => w.length === 3));
console.log(nums.filter((n) => n > 99));""",
            output="[ 12, 20 ]\n[ 'cat', 'dog' ]\n[]",
            point="filter: fewer items, each one unchanged.",
        ),
        Slide(
            title="reduce: fold into one value",
            text="reduce walks the array carrying a running value, the accumulator. Your function gets the accumulator and the next item and returns the new accumulator.",
            code=r"""const nums = [1, 2, 3, 4];
const sum = nums.reduce((acc, n) => acc + n, 0);
const max = nums.reduce((m, n) => (n > m ? n : m), -Infinity);
console.log(sum, max);""",
            output="10 4",
            point="Always pass reduce a starting value as the second argument.",
        ),
        Slide(
            title="reduce into an object",
            text="The accumulator can be anything, such as an object of counts. ?? 0 starts a count at zero the first time a key is seen.",
            code=r"""const votes = ["a", "b", "a", "c", "a"];
const counts = votes.reduce((acc, v) => {
  acc[v] = (acc[v] ?? 0) + 1;
  return acc;
}, {});
console.log(counts);""",
            output="{ a: 3, b: 1, c: 1 }",
            point="Counting with reduce: an object of key to count.",
        ),
        Slide(
            title="Chaining methods",
            text="Because map and filter return new arrays, you can chain them into a pipeline that reads like a recipe: keep these, turn them into that, add them up.",
            code=r"""const cart = [
  { item: "pen", price: 2, qty: 3 },
  { item: "book", price: 12, qty: 1 },
  { item: "bag", price: 30, qty: 0 },
];
const total = cart
  .filter((l) => l.qty > 0)
  .map((l) => l.price * l.qty)
  .reduce((sum, n) => sum + n, 0);
console.log(total);""",
            output="18",
            point="filter, then map, then reduce: each step does one thing.",
        ),
        Slide(
            title="find and findIndex",
            text="find returns the first item that matches, or undefined if none does. findIndex returns its position, or -1.",
            code=r"""const users = [
  { name: "Linus", age: 28 },
  { name: "Ada", age: 36 },
];
console.log(users.find((u) => u.age > 30));
console.log(users.findIndex((u) => u.age > 30));
console.log(users.find((u) => u.age > 90));""",
            output="{ name: 'Ada', age: 36 }\n1\nundefined",
            point="find gives one item; filter gives an array of all of them.",
        ),
        Slide(
            title="some and every",
            text="some asks whether at least one item passes, every whether all of them do. Both stop early once the answer is known. every on an empty array is true.",
            code=r"""const nums = [1, 3, 5];
console.log(nums.every((n) => n % 2 === 1));
console.log(nums.some((n) => n > 4));
console.log(nums.some((n) => n > 9));
console.log([].every((n) => n > 9));""",
            output="true\ntrue\nfalse\ntrue",
            point="some: any match. every: all match (and true when empty).",
        ),
        Slide(
            title="Sorting records",
            text="A compare function returns a negative number to put a first, positive to put b first. For text, localeCompare sorts the way a dictionary does.",
            code=r"""const users = [
  { name: "Grace", age: 45 },
  { name: "ada", age: 36 },
  { name: "Linus", age: 28 },
];
const byAge = users.toSorted((a, b) => a.age - b.age);
console.log(byAge.map((u) => u.name));
const byName = users.toSorted((a, b) => a.name.localeCompare(b.name));
console.log(byName.map((u) => u.name));""",
            output="[ 'Linus', 'ada', 'Grace' ]\n[ 'ada', 'Grace', 'Linus' ]",
            point="a.age - b.age sorts up; b.age - a.age sorts down.",
        ),
        Slide(
            title="toSorted, toReversed, with",
            text="sort, reverse and assigning by index change the array in place. Their newer partners return a changed copy and leave the original exactly as it was.",
            code=r"""const a = [3, 1, 2];
console.log(a.toSorted());
console.log(a.toReversed());
console.log(a.with(0, 9));
console.log(a);""",
            output="[ 1, 2, 3 ]\n[ 2, 1, 3 ]\n[ 9, 1, 2 ]\n[ 3, 1, 2 ]",
            point="Prefer the to... methods when other code shares the array.",
        ),
        Slide(
            title="flat and flatMap",
            text="flat removes one level of nesting, or more if you ask. flatMap maps each item to an array and joins them all into one.",
            code=r"""const nested = [[1, 2], [3, [4]]];
console.log(nested.flat());
console.log(nested.flat(Infinity));
const lines = ["a b", "c"];
console.log(lines.flatMap((s) => s.split(" ")));""",
            output="[ 1, 2, 3, [ 4 ] ]\n[ 1, 2, 3, 4 ]\n[ 'a', 'b', 'c' ]",
            point="flatMap = map then flat, in one step.",
        ),
        Slide(
            title="forEach returns nothing",
            text="forEach is for doing something with each item, like printing. It always returns undefined, so use map when you want the results back.",
            code=r"""const nums = [1, 2];
const a = nums.forEach((n) => n * 2);
const b = nums.map((n) => n * 2);
console.log(a);
console.log(b);""",
            output="undefined\n[ 2, 4 ]",
            point="Want a new array? map. Just doing something? forEach.",
        ),
        Slide(
            title="Object.groupBy",
            text="Object.groupBy sorts items into buckets by a key you choose, and returns an object of arrays. It replaces a common hand-written reduce.",
            code=r"""const pets = [
  { name: "Rex", kind: "dog" },
  { name: "Tom", kind: "cat" },
  { name: "Fido", kind: "dog" },
];
const byKind = Object.groupBy(pets, (p) => p.kind);
console.log(Object.keys(byKind));
console.log(byKind.dog.map((p) => p.name));""",
            output="[ 'dog', 'cat' ]\n[ 'Rex', 'Fido' ]",
            point="groupBy: one array in, an object of arrays out.",
        ),
    ),
)
