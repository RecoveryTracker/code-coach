"""Modern Syntax (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 52

DECK = Deck(
    id="js-modern",
    title="Modern Syntax",
    language="javascript",
    blurb="Destructuring, swapping, rest and spread, optional chaining, ?? and logical assignment, string helpers and BigInt.",
    slides=(
        Slide(
            title="Multi-line template literals",
            text="A backtick string can run over several lines, and the line breaks are kept. No more \\n and + to build a paragraph.",
            code=r"""const name = "Ada";
const note = `Dear ${name},
see you at ${9 + 1}.`;
console.log(note);""",
            output="Dear Ada,\nsee you at 10.",
            point="Backticks keep line breaks and fill in ${values}.",
        ),
        Slide(
            title="Destructuring arrays",
            text="const [a, b] = arr takes items by position. ...rest collects whatever is left into a new array.",
            code=r"""const [first, second, ...rest] = [1, 2, 3, 4];
console.log(first, second, rest);
const [, two] = ["skip", "keep"];
console.log(two);""",
            output="1 2 [ 3, 4 ]\nkeep",
            point="Array destructuring is by position; leave a gap to skip one.",
        ),
        Slide(
            title="Swapping in one line",
            text="Destructuring an array literal swaps two variables without a temporary third one.",
            code=r"""let a = 1;
let b = 2;
[a, b] = [b, a];
console.log(a, b);""",
            output="2 1",
            point="[a, b] = [b, a] swaps.",
        ),
        Slide(
            title="Destructuring parameters",
            text="A function can unpack the object it is given right in its parameter list, nested fields included. The call then reads like named arguments.",
            code=r"""function label({ name, address: { city } }) {
  return `${name} in ${city}`;
}
const user = { name: "Ada", address: { city: "Leeds" } };
console.log(label(user));""",
            output="Ada in Leeds",
            point="Unpack an options object in the parameter list.",
        ),
        Slide(
            title="Rest in objects",
            text="const { a, ...others } = obj takes a out and puts every other field in a new object. A tidy way to drop fields you must not pass on.",
            code=r"""const record = { name: "Ada", password: "x", age: 36 };
const { password, ...safe } = record;
console.log(safe);""",
            output="{ name: 'Ada', age: 36 }",
            point="...rest in an object collects the fields you did not name.",
        ),
        Slide(
            title="Optional chaining ?.",
            text="a?.b stops and gives undefined when a is null or undefined, instead of crashing. It works for calls with ?.() and for indexes with ?.[].",
            code=r"""const user = { profile: null, tags: [] };
console.log(user.profile?.email);
console.log(user.settings?.theme);
console.log(user.greet?.());
console.log(user.tags?.[0]);""",
            output="undefined\nundefined\nundefined\nundefined",
            point="?. turns a crash on a missing value into undefined.",
        ),
        Slide(
            title="?? versus ||",
            text="|| falls back on any falsy value, so it throws away 0 and empty text. ?? only falls back on null or undefined, which is usually what you mean by missing.",
            code=r"""const count = 0;
const name = "";
console.log(count || 10, count ?? 10);
console.log([name || "anon", name ?? "anon"]);
console.log(null ?? "default");""",
            output="10 0\n[ 'anon', '' ]\ndefault",
            point="Use ?? for defaults so 0 and '' are kept.",
        ),
        Slide(
            title="Logical assignment",
            text="a ??= b sets a only if it is null or undefined. ||= sets it if it is falsy, and &&= only if it is truthy.",
            code=r"""let a = null;
a ??= 5;
let b = 0;
b ||= 7;
let c = 1;
c &&= 9;
console.log(a, b, c);""",
            output="5 7 9",
            point="??= fills in a value only when there is none.",
        ),
        Slide(
            title="Returning an object from =>",
            text="An arrow followed by { is read as a function body, not an object. Wrap the object in brackets to return it.",
            code=r"""const make = (n) => ({ id: n });
const broken = (n) => { id: n };
console.log(make(1));
console.log(broken(1));""",
            output="{ id: 1 }\nundefined",
            point="=> ({ ... }) returns an object; => { ... } is a body.",
        ),
        Slide(
            title="Adding fields conditionally",
            text="Spreading false or undefined into an object adds nothing. So ...(cond && { b: 2 }) adds the field only when the condition holds.",
            code=r"""const withB = true;
const withC = false;
const o = { a: 1, ...(withB && { b: 2 }), ...(withC && { c: 3 }) };
console.log(o);""",
            output="{ a: 1, b: 2 }",
            point="...(cond && { key }) adds a field only when cond is true.",
        ),
        Slide(
            title="Handy string methods",
            text="padStart fills on the left to a set width, trim strips spaces from both ends, repeat copies a string, and replaceAll swaps every match.",
            code=r"""console.log("5".padStart(3, "0"));
console.log("  hi  ".trim() + "|");
console.log("ab".repeat(3));
console.log("a-b-c".replaceAll("-", "+"));""",
            output="005\nhi|\nababab\na+b+c",
            point="Learn the string toolbox before reaching for a loop.",
        ),
        Slide(
            title="Big numbers and BigInt",
            text="Underscores make big literals readable. Above 2 ** 53 ordinary numbers lose precision; BigInt values, written with an n, stay exact.",
            code=r"""const million = 1_000_000;
console.log(million);
console.log(2 ** 53 + 1);
console.log(2n ** 53n + 1n);""",
            output="1000000\n9007199254740992\n9007199254740993n",
            point="Past 2 ** 53, use BigInt for exact whole numbers.",
        ),
    ),
)
