"""Decisions and Loops (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="js-control",
    title="Decisions and Loops",
    language="javascript",
    blurb="if and else, truthy and falsy, the ternary, switch, for, for...of, while, break and continue.",
    slides=(
        Slide(
            title="if, else if, else",
            text="The conditions are checked in order and the first true one wins. The rest are skipped, even if they would also be true.",
            code=r"""const temp = 18;
if (temp > 25) {
  console.log("hot");
} else if (temp > 15) {
  console.log("mild");
} else {
  console.log("cold");
}""",
            output="mild",
            point="Only the first matching branch runs.",
        ),
        Slide(
            title="Truthy and falsy",
            text="An if accepts any value, not just true or false. 0, the empty string, null, undefined and NaN count as false. Everything else counts as true, even \"0\" and an empty array.",
            code=r"""const vals = {
  "0": 0, '""': "", null: null, NaN: NaN, '"0"': "0", "[]": [],
};
for (const [label, v] of Object.entries(vals)) {
  console.log(label, v ? "truthy" : "falsy");
}""",
            output='0 falsy\n"" falsy\nnull falsy\nNaN falsy\n"0" truthy\n[] truthy',
            point="Falsy: false, 0, '', null, undefined, NaN. All else is truthy.",
        ),
        Slide(
            title="The ternary operator",
            text="cond ? a : b picks one of two values in a single expression. It is handy for short either-or choices, but nesting them quickly gets hard to read.",
            code=r"""const score = 72;
const grade = score >= 50 ? "pass" : "fail";
console.log(grade);
const n = 3;
console.log(`${n} item${n === 1 ? "" : "s"}`);""",
            output="pass\n3 items",
            point="A ternary is an if/else that produces a value.",
        ),
        Slide(
            title="switch",
            text="switch compares one value against each case with ===. Without break, the code falls through into the next case, which lets two cases share one body.",
            code=r"""function kind(day) {
  switch (day) {
    case "Sat":
    case "Sun":
      return "weekend";
    default:
      return "weekday";
  }
}
console.log(kind("Sun"), kind("Mon"));""",
            output="weekend weekday",
            point="End each case with break or return, unless you mean to fall through.",
        ),
        Slide(
            title="Guard clauses",
            text="Check for the bad cases first and return early. The main logic then sits at the left margin instead of deep inside nested ifs.",
            code=r"""function price(qty) {
  if (qty <= 0) return "nothing to buy";
  if (qty > 99) return "too many";
  return `total: ${qty * 5}`;
}
console.log(price(0));
console.log(price(3));""",
            output="nothing to buy\ntotal: 15",
            point="Handle the exceptions first, then the normal case.",
        ),
        Slide(
            title="The counting for loop",
            text="for (start; condition; step) runs while the condition holds. i++ adds one each time round, so this counts 0, 1, 2 and stops before 3.",
            code=r"""for (let i = 0; i < 3; i++) {
  console.log("lap", i);
}
let total = 0;
for (let i = 1; i <= 4; i++) total += i;
console.log(total);""",
            output="lap 0\nlap 1\nlap 2\n10",
            point="i < n runs exactly n times, starting from 0.",
        ),
        Slide(
            title="for...of: each item",
            text="for...of gives you each item of an array, or each character of a string, without any index bookkeeping. It is the loop to reach for first.",
            code=r"""const fruits = ["apple", "fig", "kiwi"];
for (const fruit of fruits) {
  console.log(fruit.toUpperCase());
}
for (const ch of "hey") console.log(ch);""",
            output="APPLE\nFIG\nKIWI\nh\ne\ny",
            point="for...of when you need the items, not the positions.",
        ),
        Slide(
            title="Index and item together",
            text="entries() gives [index, item] pairs, and destructuring splits each pair into two names. That is cleaner than counting by hand.",
            code=r"""const podium = ["Ada", "Grace", "Linus"];
for (const [i, name] of podium.entries()) {
  console.log(`${i + 1}. ${name}`);
}""",
            output="1. Ada\n2. Grace\n3. Linus",
            point="Use entries() when you need both the position and the value.",
        ),
        Slide(
            title="while",
            text="while repeats as long as its condition is true, for when you do not know the count in advance. Something inside must change, or it never stops.",
            code=r"""let n = 100;
let steps = 0;
while (n > 1) {
  n = Math.floor(n / 2);
  steps++;
}
console.log(n, steps);""",
            output="1 6",
            point="A while loop needs something that eventually makes it false.",
        ),
        Slide(
            title="break and continue",
            text="continue skips to the next round of the loop. break leaves the loop entirely.",
            code=r"""for (let i = 1; i <= 10; i++) {
  if (i % 2 === 0) continue;
  if (i > 7) break;
  console.log(i);
}""",
            output="1\n3\n5\n7",
            point="continue skips one round; break ends the loop.",
        ),
        Slide(
            title="for...in walks object keys",
            text="for...in gives the keys of an object, as strings. Use it for objects, and for...of for arrays.",
            code=r"""const stock = { pens: 4, books: 0, bags: 2 };
for (const key in stock) {
  if (stock[key] > 0) console.log(key, stock[key]);
}""",
            output="pens 4\nbags 2",
            point="for...in: object keys. for...of: array items.",
        ),
        Slide(
            title="FizzBuzz",
            text="The classic first exercise puts it all together: a loop, the remainder operator and two ifs. To keep the slide short, it only prints from 9 on.",
            code=r"""for (let i = 1; i <= 15; i++) {
  let out = "";
  if (i % 3 === 0) out += "Fizz";
  if (i % 5 === 0) out += "Buzz";
  if (out && i > 8) console.log(i, out);
}""",
            output="9 Fizz\n10 Buzz\n12 Fizz\n15 FizzBuzz",
            point="Building the text up avoids a special case for 15.",
        ),
    ),
)
