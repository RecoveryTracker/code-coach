"""JavaScript Basics: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="js-basics",
    title="JavaScript Basics",
    language="javascript",
    blurb="console.log, const and let, the types, numbers, strings, template literals, conversions and comparisons.",
    slides=(
        Slide(
            title="Printing with console.log",
            text="console.log prints whatever you give it. Several values are printed on one line with spaces between, and statements run top to bottom.",
            code=r"""console.log("Hello, world!");
console.log("one", "two", 3);
console.log(2 + 3 * 4);""",
            output="Hello, world!\none two 3\n14",
            point="console.log is how you see what your code is doing.",
        ),
        Slide(
            title="const and let",
            text="A variable is a name for a value. Use const by default, and let only when the value has to change later.",
            code=r"""const name = "Ada";
let score = 0;
score = score + 10;
score += 5;
console.log(name, score);""",
            output="Ada 15",
            point="const unless it must change; then let. Never var.",
        ),
        Slide(
            title="const cannot be reassigned",
            text="Trying to point a const at a new value throws a TypeError. Here try and catch let the program keep going so you can see the error's name.",
            code=r"""const x = 1;
try {
  x = 2;
} catch (e) {
  console.log(e.name);
}
console.log(x);""",
            output="TypeError\n1",
            point="Reassigning a const is an error, not a silent change.",
        ),
        Slide(
            title="typeof and the types",
            text="typeof names a value's type. Integers and decimals are both number. typeof null says object, a famous quirk kept since 1995.",
            code=r"""console.log(typeof "hi");
console.log(typeof 42, typeof 4.2);
console.log(typeof true);
console.log(typeof undefined);
console.log(typeof null);
console.log(typeof [1, 2]);""",
            output="string\nnumber number\nboolean\nundefined\nobject\nobject",
            point="typeof null is 'object' and typeof [] is 'object' too.",
        ),
        Slide(
            title="Numbers: one type for all",
            text="Division gives decimals, % is the remainder and ** is a power. Math.floor rounds down. Decimals are stored in binary, so 0.1 + 0.2 is not exactly 0.3.",
            code=r"""console.log(7 / 2);
console.log(7 % 2);
console.log(2 ** 10);
console.log(Math.floor(7 / 2));
console.log(0.1 + 0.2);""",
            output="3.5\n1\n1024\n3\n0.30000000000000004",
            point="One number type; watch out for decimal rounding.",
        ),
        Slide(
            title="Strings",
            text="A string is text. length counts its characters, positions start at 0, and at(-1) reads from the end. Methods like slice return new strings and never change the original.",
            code=r"""const s = "JavaScript";
console.log(s.length);
console.log(s[0], s.at(-1));
console.log(s.toUpperCase());
console.log(s.slice(0, 4));
console.log(s.includes("Script"));""",
            output="10\nJ t\nJAVASCRIPT\nJava\ntrue",
            point="Strings are read-only: every method returns a new one.",
        ),
        Slide(
            title="Template literals",
            text="Backtick strings can hold ${expressions}, which are worked out and put into the text. Here $${...} prints a dollar sign and then the value.",
            code=r"""const item = "tea";
const price = 3;
const qty = 2;
console.log(`${qty} x ${item} = $${price * qty}`);""",
            output="2 x tea = $6",
            point="Use backticks and ${} instead of gluing strings with +.",
        ),
        Slide(
            title="+ joins text, - does maths",
            text="If either side of + is a string, + joins text. The other maths operators turn strings into numbers. It works left to right, so the order matters.",
            code=r"""console.log("5" + 1);
console.log("5" - 1);
console.log(1 + 2 + "3");
console.log("1" + 2 + 3);
console.log(Number("42") + 1);""",
            output="51\n4\n33\n123\n43",
            point="Convert text to a number with Number() before adding.",
        ),
        Slide(
            title="Converting between types",
            text="Number() converts a whole string or gives NaN, meaning not a number. parseInt reads digits until it meets something else. Only the empty string is false as a Boolean.",
            code=r"""console.log(Number("3.5"));
console.log(Number("abc"));
console.log(parseInt("42px"));
console.log(String(99) + "!");
console.log(Boolean(""), Boolean("0"));""",
            output="3.5\nNaN\n42\n99!\nfalse true",
            point="Number() is strict, parseInt() is forgiving.",
        ),
        Slide(
            title="undefined and null",
            text="A variable with no value yet is undefined. null is an empty value you set on purpose. Loose == says they are equal, strict === says they are not.",
            code=r"""let a;
const b = null;
console.log(a);
console.log(b);
console.log(a == b, a === b);""",
            output="undefined\nnull\ntrue false",
            point="undefined: not set yet. null: deliberately empty.",
        ),
        Slide(
            title="Comparing values",
            text="=== compares value and type, == converts types first. Using === and !== everywhere means a string never quietly equals a number.",
            code=r"""console.log(3 > 2, 3 >= 3);
console.log("5" == 5);
console.log("5" === 5);
console.log(5 !== 6);""",
            output="true true\ntrue\nfalse\ntrue",
            point="Always use === and !==.",
        ),
        Slide(
            title="Booleans and logic",
            text="&& is and, || is or, ! is not. They combine conditions into one true or false answer.",
            code=r"""const age = 20;
const member = false;
console.log(age >= 18 && member);
console.log(age >= 18 || member);
console.log(!member);""",
            output="false\ntrue\ntrue",
            point="&& needs both, || needs either, ! flips it.",
        ),
    ),
)
