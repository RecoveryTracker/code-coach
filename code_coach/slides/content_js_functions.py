"""Functions (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="js-functions",
    title="Functions",
    language="javascript",
    blurb="Declarations, return, arrow functions, defaults, rest parameters, callbacks, hoisting and pure functions.",
    slides=(
        Slide(
            title="Declaring and calling",
            text="A function takes inputs, called parameters, does some work and returns a result. Define it once and call it as often as you like.",
            code=r"""function area(width, height) {
  return width * height;
}
console.log(area(3, 4));
console.log(area(10, 2) + area(1, 1));""",
            output="12\n21",
            point="Parameters go in, return sends the answer out.",
        ),
        Slide(
            title="Forgetting return",
            text="A function without a return statement gives back undefined. The sum is worked out and then thrown away.",
            code=r"""function addBroken(a, b) {
  a + b;
}
function add(a, b) {
  return a + b;
}
console.log(addBroken(2, 3), add(2, 3));""",
            output="undefined 5",
            point="No return means the caller gets undefined.",
        ),
        Slide(
            title="Arrow functions",
            text="Arrows are a shorter way to write a function. With a single expression after the arrow, that expression is returned automatically.",
            code=r"""const double = (n) => n * 2;
const add = (a, b) => a + b;
const greet = () => "hi";
console.log(double(21), add(2, 3), greet());""",
            output="42 5 hi",
            point="(params) => expression returns the expression.",
        ),
        Slide(
            title="Arrow with braces needs return",
            text="Once an arrow has curly braces, it is a full function body again, and nothing is returned unless you write return.",
            code=r"""const f = (n) => { n * 2; };
const g = (n) => { return n * 2; };
const h = (n) => n * 2;
console.log(f(4), g(4), h(4));""",
            output="undefined 8 8",
            point="Braces mean you must write return yourself.",
        ),
        Slide(
            title="Default parameters",
            text="A default is used when an argument is missing or passed as undefined. It saves writing if (name === undefined) at the top of the function.",
            code=r"""function greet(name = "friend") {
  return `Hi, ${name}!`;
}
console.log(greet());
console.log(greet("Ada"));
console.log(greet(undefined));""",
            output="Hi, friend!\nHi, Ada!\nHi, friend!",
            point="Defaults fill in missing or undefined arguments.",
        ),
        Slide(
            title="Missing and extra arguments",
            text="JavaScript never complains about the number of arguments. Missing ones are undefined and extra ones are ignored.",
            code=r"""function show(a, b) {
  console.log(a, b);
}
show(1);
show(1, 2, 3);""",
            output="1 undefined\n1 2",
            point="Argument counts are not checked: watch for undefined.",
        ),
        Slide(
            title="Rest parameters",
            text="...name collects any number of arguments into a real array. It must be the last parameter.",
            code=r"""function sum(...nums) {
  let total = 0;
  for (const n of nums) total += n;
  return total;
}
console.log(sum(1, 2, 3));
console.log(sum());""",
            output="6\n0",
            point="...rest gathers all the remaining arguments into an array.",
        ),
        Slide(
            title="Functions are values",
            text="A function can be stored in a variable, passed to another function and called from there. Here twice calls whatever function it is given two times.",
            code=r"""const shout = (s) => s.toUpperCase() + "!";
function twice(f, x) {
  return f(f(x));
}
console.log(twice(shout, "hi"));
console.log(twice((n) => n + 10, 1));""",
            output="HI!!\n21",
            point="Passing functions around is everyday JavaScript.",
        ),
        Slide(
            title="Callbacks",
            text="A callback is a function you hand to someone else to call. forEach calls yours once per item, with the item and its index.",
            code=r"""const scores = [3, 1, 2];
scores.forEach((n, i) => {
  console.log(`#${i}: ${n}`);
});""",
            output="#0: 3\n#1: 1\n#2: 2",
            point="You write the callback; forEach decides when to call it.",
        ),
        Slide(
            title="Returning several values",
            text="A function returns one value, but that value can be an object. Destructuring then pulls the parts back out by name.",
            code=r"""function minMax(arr) {
  return { min: Math.min(...arr), max: Math.max(...arr) };
}
const { min, max } = minMax([4, 9, 1]);
console.log(min, max);""",
            output="1 9",
            point="Return an object to hand back several named results.",
        ),
        Slide(
            title="Hoisting",
            text="A function declaration can be called above the line that defines it. An arrow stored in a const cannot: until its line runs, using it is a ReferenceError.",
            code=r"""console.log(square(4));
function square(n) { return n * n; }
try {
  cube(2);
} catch (e) {
  console.log(e.name);
}
const cube = (n) => n ** 3;""",
            output="16\nReferenceError",
            point="Declarations are hoisted whole; const arrows are not.",
        ),
        Slide(
            title="Pure functions",
            text="A pure function depends only on its inputs and changes nothing outside itself. Called with the same arguments, it always gives the same answer.",
            code=r"""let total = 0;
function addImpure(n) {
  total += n;
  return total;
}
const addPure = (t, n) => t + n;
console.log(addImpure(5), addImpure(5));
console.log(addPure(0, 5), addPure(0, 5));""",
            output="5 10\n5 5",
            point="Same input, same output, no side effects: easy to test.",
        ),
    ),
)
