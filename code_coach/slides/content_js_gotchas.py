"""JavaScript Gotchas: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 70

DECK = Deck(
    id="js-gotchas",
    title="Gotchas",
    language="javascript",
    blurb="Decimal maths, NaN, typeof null, == coercion, + on arrays, default sort, map(parseInt), freeze, ASI and more.",
    slides=(
        Slide(
            title="0.1 + 0.2",
            text="Decimals are stored in binary, so most cannot be held exactly. Never compare decimal results with ===; round them, or compare within a tiny margin.",
            code=r"""console.log(0.1 + 0.2 === 0.3);
console.log(Math.abs(0.1 + 0.2 - 0.3) < Number.EPSILON);
console.log((0.1 + 0.2).toFixed(2));""",
            output="false\ntrue\n0.30",
            point="For money, count whole cents, not fractions of a pound or dollar.",
        ),
        Slide(
            title="NaN is not equal to itself",
            text="NaN is the one value that is not === to itself. The old global isNaN converts its argument first, so Number.isNaN is the one to trust.",
            code=r"""console.log(NaN === NaN);
console.log(Number.isNaN(NaN));
console.log(isNaN("hello"), Number.isNaN("hello"));""",
            output="false\ntrue\ntrue false",
            point="Test for NaN with Number.isNaN, never ===.",
        ),
        Slide(
            title="typeof can mislead",
            text="typeof null and typeof [] both say object. Use === null to test for null and Array.isArray to test for an array.",
            code=r"""console.log(typeof null, typeof [], typeof {});
console.log(Array.isArray([]), Array.isArray({}));
const v = null;
console.log(v === null);""",
            output="object object object\ntrue false\ntrue",
            point="Array.isArray and === null, not typeof.",
        ),
        Slide(
            title="== converts behind your back",
            text="Loose equality converts its sides by complicated rules, and the results are not even consistent with each other. This is why === is the rule.",
            code=r"""console.log(0 == "", 0 == "0", "" == "0");
console.log(null == 0, null == undefined);
console.log([] == false);""",
            output="true true false\nfalse true\ntrue",
            point="0 == '' and 0 == '0', yet '' != '0'. Use ===.",
        ),
        Slide(
            title="+ on arrays and objects",
            text="+ turns arrays and objects into strings before joining them. Two empty arrays make an empty string, and an object becomes [object Object].",
            code=r"""console.log(JSON.stringify([] + []));
console.log([1, 2] + [3]);
console.log({} + "x");""",
            output='""\n1,23\n[object Object]x',
            point="Seeing [object Object] means an object was turned into text.",
        ),
        Slide(
            title="sort's default order",
            text="With no compare function, sort compares everything as strings. Numbers sort by their first digit, and every capital letter comes before every lower-case one.",
            code=r"""console.log([10, 9, 1].sort());
console.log(["b", "a", "C"].sort());
console.log([10, 9, 1].sort((x, y) => x - y));""",
            output="[ 1, 10, 9 ]\n[ 'C', 'a', 'b' ]\n[ 1, 9, 10 ]",
            point="Numbers need sort((a, b) => a - b).",
        ),
        Slide(
            title="map(parseInt)",
            text="map passes each item and its index. parseInt takes the index as its number base, so base 1 and base 2 give NaN. Pass a function that takes one argument instead.",
            code=r"""console.log(["1", "2", "3"].map(parseInt));
console.log(["1", "2", "3"].map(Number));
console.log(["1", "2", "3"].map((s) => parseInt(s, 10)));""",
            output="[ 1, NaN, NaN ]\n[ 1, 2, 3 ]\n[ 1, 2, 3 ]",
            point="Know what arguments a callback will be given.",
        ),
        Slide(
            title="const is not frozen",
            text="const stops the name being reassigned, but the object's fields can still change. Object.freeze locks the fields; in a module, writing to a frozen field throws.",
            code=r"""const cfg = { debug: false };
cfg.debug = true;
console.log(cfg);
Object.freeze(cfg);
try { cfg.debug = false; } catch (e) { console.log(e.name); }""",
            output="{ debug: true }\nTypeError",
            point="const fixes the name; freeze fixes the fields.",
        ),
        Slide(
            title="return on its own line",
            text="JavaScript inserts a semicolon after a bare return at the end of a line. The object below is never reached, so the function returns undefined.",
            code=r"""function get() {
  return
  { ok: true };
}
console.log(get());""",
            output="undefined",
            point="Start what you return on the same line as return.",
        ),
        Slide(
            title="Number() edge cases",
            text="Number turns an empty or blank string, and null, into 0, but undefined into NaN. parseInt reads 0x as hexadecimal.",
            code=r"""console.log(Number(""), Number(" "), Number(null));
console.log(Number(undefined));
console.log(parseInt("08"), parseInt("0x10"));""",
            output="0 0 0\nNaN\n8 16",
            point="Check for empty input before converting it to a number.",
        ),
        Slide(
            title="length can be written",
            text="Setting length shorter cuts the array. Writing past the end leaves empty holes, which are not the same as undefined values.",
            code=r"""const a = [1, 2, 3];
a.length = 1;
console.log(a);
const b = [];
b[3] = "x";
console.log(b.length, b);""",
            output="[ 1 ]\n4 [ <3 empty items>, 'x' ]",
            point="Do not write far past the end of an array.",
        ),
        Slide(
            title="Defaults are fresh each call",
            text="Unlike Python, a JavaScript default value is created again on every call. A default array is never shared between calls.",
            code=r"""function add(item, list = []) {
  list.push(item);
  return list;
}
console.log(add(1));
console.log(add(2));""",
            output="[ 1 ]\n[ 2 ]",
            point="JavaScript defaults are evaluated at call time.",
        ),
    ),
)
