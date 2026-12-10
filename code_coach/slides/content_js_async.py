"""Async JavaScript: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree.
Timer delays only ever decide an ORDER (10 ms before 30 ms), never a printed time."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 65

DECK = Deck(
    id="js-async",
    title="Async: the Event Loop and Promises",
    language="javascript",
    blurb="Sync first, then microtasks, then timers; making and chaining promises, async/await, all, allSettled, race and any.",
    slides=(
        Slide(
            title="Synchronous code goes first",
            text="setTimeout does not pause anything. It schedules a callback for later, and all of the code already running finishes first, even with a delay of 0.",
            code=r"""console.log("A");
setTimeout(() => console.log("C"), 0);
console.log("B");""",
            output="A\nB\nC",
            point="A timer callback waits until the current code is done.",
        ),
        Slide(
            title="Microtasks before timers",
            text="Promise callbacks are microtasks, and they all run before the next timer. So the order is: plain code, then promises, then timers.",
            code=r"""console.log("A");
setTimeout(() => console.log("D"), 0);
Promise.resolve().then(() => console.log("C"));
console.log("B");""",
            output="A\nB\nC\nD",
            point="Sync, then microtasks (promises), then tasks (timers).",
        ),
        Slide(
            title="Making a promise",
            text="new Promise gives you a resolve function to call when the value is ready. Here the value arrives after a short timer, so the line after it prints first.",
            code=r"""const wait = (ms, v) =>
  new Promise((resolve) => setTimeout(() => resolve(v), ms));
wait(10, "done").then((v) => console.log(v));
console.log("waiting...");""",
            output="waiting...\ndone",
            point="A promise is a value that arrives later.",
        ),
        Slide(
            title="Chaining then",
            text="Each then gets the previous step's return value and passes its own on. The chain reads as a sequence of steps.",
            code=r"""Promise.resolve(2)
  .then((n) => n * 10)
  .then((n) => n + 1)
  .then((n) => console.log(n));""",
            output="21",
            point="Whatever a then returns becomes the next then's input.",
        ),
        Slide(
            title="catch and finally in a chain",
            text="A throw anywhere in the chain skips the remaining then steps and lands in the next catch. finally runs either way.",
            code=r"""Promise.resolve(1)
  .then(() => { throw new Error("boom"); })
  .then(() => console.log("skipped"))
  .catch((e) => console.log("caught", e.message))
  .finally(() => console.log("done"));""",
            output="caught boom\ndone",
            point="One catch at the end handles a failure in any step.",
        ),
        Slide(
            title="async and await",
            text="await pauses only the async function it is in until the promise settles, then hands back the value. The code reads top to bottom like ordinary code.",
            code=r"""const wait = (ms, v) =>
  new Promise((resolve) => setTimeout(() => resolve(v), ms));
async function main() {
  console.log("start");
  const v = await wait(10, "data");
  console.log("got", v);
  return v.length;
}
console.log(await main());""",
            output="start\ngot data\n4",
            point="await unwraps a promise without blocking the program.",
        ),
        Slide(
            title="async always returns a promise",
            text="Even a plain return value from an async function comes back wrapped in a promise. You need await or then to get at it.",
            code=r"""async function one() {
  return 1;
}
const p = one();
console.log(p instanceof Promise);
console.log(await p);""",
            output="true\n1",
            point="Calling an async function gives a promise, never the value.",
        ),
        Slide(
            title="Promise.all runs in parallel",
            text="Promise.all starts everything at once and waits for all of it. The fast one finishes first, but the results come back in the order you asked for them.",
            code=r"""const wait = (ms, v) =>
  new Promise((resolve) => setTimeout(() => {
    console.log("finished", v);
    resolve(v);
  }, ms));
const results = await Promise.all([wait(30, "slow"), wait(10, "fast")]);
console.log(results);""",
            output="finished fast\nfinished slow\n[ 'slow', 'fast' ]",
            point="all: parallel work, results in the original order.",
        ),
        Slide(
            title="Promise.all fails fast",
            text="If any promise passed to Promise.all rejects, the whole thing rejects with that error, and the other results are lost.",
            code=r"""try {
  await Promise.all([
    Promise.resolve(1),
    Promise.reject(new Error("one failed")),
  ]);
} catch (e) {
  console.log(e.message);
}""",
            output="one failed",
            point="One failure rejects all of Promise.all.",
        ),
        Slide(
            title="Promise.allSettled",
            text="allSettled always waits for every promise and reports each one as fulfilled or rejected. Use it when one failure should not cancel the rest.",
            code=r"""const results = await Promise.allSettled([
  Promise.resolve(1),
  Promise.reject(new Error("no")),
]);
console.log(results.map((r) => r.status));
console.log(results[1].reason.message);""",
            output="[ 'fulfilled', 'rejected' ]\nno",
            point="allSettled: every outcome, success or failure.",
        ),
        Slide(
            title="race and any",
            text="race settles with whichever promise settles first, good for timeouts. any waits for the first success and ignores failures unless they all fail.",
            code=r"""const wait = (ms, v) =>
  new Promise((resolve) => setTimeout(() => resolve(v), ms));
console.log(await Promise.race([wait(30, "slow"), wait(10, "fast")]));
console.log(await Promise.any([
  Promise.reject(new Error("x")),
  wait(5, "ok"),
]));""",
            output="fast\nok",
            point="race: first to settle. any: first to succeed.",
        ),
        Slide(
            title="One at a time, or all at once",
            text="await inside a loop handles items one after another, which is right when each step needs the last. When they are independent, map them to promises and await them together.",
            code=r"""const ids = [1, 2, 3];
for (const id of ids) {
  await null;
  console.log("loaded", id);
}
const all = await Promise.all(ids.map(async (id) => id * 10));
console.log(all);""",
            output="loaded 1\nloaded 2\nloaded 3\n[ 10, 20, 30 ]",
            point="Independent work? Promise.all, not await in a loop.",
        ),
    ),
)
