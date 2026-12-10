"""Scope and Closures (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="js-closures",
    title="Scope and Closures",
    language="javascript",
    blurb="Block scope, var and hoisting, the temporal dead zone, closures, private state, factories, once and memoize.",
    slides=(
        Slide(
            title="Block scope",
            text="let and const belong to the nearest pair of braces. An inner block can reuse a name, which hides the outer one only inside that block.",
            code=r"""const x = "outer";
{
  const x = "inner";
  console.log(x);
}
console.log(x);""",
            output="inner\nouter",
            point="Each { } block can have its own let and const names.",
        ),
        Slide(
            title="Inner sees outer, not back",
            text="Code inside a function can read names from outside it. Names made inside the function cannot be seen from outside.",
            code=r"""const app = "Coach";
function show() {
  const msg = "hi";
  return `${msg} from ${app}`;
}
console.log(show());
console.log(typeof msg);""",
            output="hi from Coach\nundefined",
            point="Scope looks outward, never inward.",
        ),
        Slide(
            title="var ignores blocks",
            text="var belongs to the whole function, not the block, so it leaks out of an if. let stays inside, which is one reason var was replaced.",
            code=r"""if (true) {
  var v = 1;
  let l = 2;
}
console.log(v);
console.log(typeof l);""",
            output="1\nundefined",
            point="var leaks out of blocks; let and const do not.",
        ),
        Slide(
            title="var is hoisted as undefined",
            text="A var exists from the top of its function, but its value only arrives on its own line. Reading it early quietly gives undefined.",
            code=r"""console.log(early);
var early = 5;
console.log(early);""",
            output="undefined\n5",
            point="Early reads of var give undefined instead of an error.",
        ),
        Slide(
            title="The temporal dead zone",
            text="let and const are also known from the top of their block, but touching them before their line throws a ReferenceError. That turns a silent bug into a loud one.",
            code=r"""try {
  console.log(late);
} catch (e) {
  console.log(e.name);
}
let late = 1;""",
            output="ReferenceError",
            point="Using let or const before its line is an error, on purpose.",
        ),
        Slide(
            title="Closures remember",
            text="A function keeps access to the variables around it when it was made, even after the outer function has returned. Each call of the outer function makes a fresh set.",
            code=r"""function makeCounter() {
  let count = 0;
  return () => ++count;
}
const a = makeCounter();
const b = makeCounter();
console.log(a(), a(), b());""",
            output="1 2 1",
            point="Every closure carries its own copy of the outer variables.",
        ),
        Slide(
            title="Private state",
            text="Variables in a closure cannot be reached from outside. Only the functions you return can read or change them.",
            code=r"""function makeAccount() {
  let balance = 0;
  return {
    deposit(n) { balance += n; },
    read() { return balance; },
  };
}
const acct = makeAccount();
acct.deposit(50);
console.log(acct.read(), acct.balance);""",
            output="50 undefined",
            point="A closure is the simplest way to hide data.",
        ),
        Slide(
            title="Function factories",
            text="A function that returns a function can bake a setting in. multiplier(2) remembers k = 2 for every later call.",
            code=r"""const multiplier = (k) => (n) => n * k;
const double = multiplier(2);
const triple = multiplier(3);
console.log(double(5), triple(5));""",
            output="10 15",
            point="Factories make many similar functions from one recipe.",
        ),
        Slide(
            title="The loop and var bug",
            text="With var there is one i shared by every function, and it is 3 by the time they run. let makes a fresh binding for each round of the loop.",
            code=r"""const withVar = [];
for (var i = 0; i < 3; i++) withVar.push(() => i);
const withLet = [];
for (let j = 0; j < 3; j++) withLet.push(() => j);
console.log(withVar.map((f) => f()));
console.log(withLet.map((f) => f()));""",
            output="[ 3, 3, 3 ]\n[ 0, 1, 2 ]",
            point="let in a for loop gives each round its own variable.",
        ),
        Slide(
            title="Closures see live values",
            text="A closure does not copy a variable's value when it is made. It reads the variable itself, so it sees later changes.",
            code=r"""let count = 0;
const read = () => count;
count = 5;
console.log(read());""",
            output="5",
            point="Closures hold the variable, not a snapshot of it.",
        ),
        Slide(
            title="once",
            text="A closure can remember whether something has already happened. once wraps a function so it only ever runs the first time.",
            code=r"""function once(fn) {
  let done = false, result;
  return (...args) => {
    if (!done) { done = true; result = fn(...args); }
    return result;
  };
}
const init = once(() => { console.log("init!"); return 42; });
console.log(init(), init());""",
            output="init!\n42 42",
            point="Closures can carry flags as well as data.",
        ),
        Slide(
            title="Memoize",
            text="A closure holding a Map can cache results, so an expensive function runs only once per input. Repeated calls are answered from memory.",
            code=r"""function memo(fn) {
  const cache = new Map();
  return (n) => {
    if (!cache.has(n)) { console.log("computing", n); cache.set(n, fn(n)); }
    return cache.get(n);
  };
}
const sq = memo((n) => n * n);
console.log(sq(4), sq(4), sq(5));""",
            output="computing 4\ncomputing 5\n16 16 25",
            point="Memoizing trades memory for speed.",
        ),
    ),
)
