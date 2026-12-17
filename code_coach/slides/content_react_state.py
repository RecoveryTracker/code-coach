"""React State: a passive deck. Every `output` was worked out by hand; tests/test_slides.py mounts each example in
React 19 (tests/react_oracle.py) and requires what it logs, or else the HTML it renders, to be exactly that.

Slides cannot click, so updates are started from an effect that runs once after the first render: React treats
those the way it treats a click (one render for several sets)."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 91

DECK = Deck(
    id="react-state",
    title="React: State and Events",
    language="javascript",
    blurb="useState, renders, why a set does not change the variable, updater functions, event handlers, "
          "replacing objects and arrays, state per component, lifting state up.",
    slides=(
        Slide(
            title="useState",
            text="useState gives a component memory: the current value and a function that sets it. Each click "
                 "here would call setCount, and React would show the new count.",
            code=r"""import { useState } from "react";

export default function App() {
  const [count, setCount] = useState(0);
  return (
    <button onClick={() => setCount(count + 1)}>
      Clicked {count} times
    </button>
  );
}""",
            output="<button>Clicked 0 times</button>",
            point="const [value, setValue] = useState(start).",
        ),
        Slide(
            title="Setting state renders again",
            text="Calling the setter asks React to run the component again with the new value. Here an effect "
                 "sets n once after the first render, so there are two renders.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  console.log("render with n =", n);
  useEffect(() => setN(5), []);
  return <p>{n}</p>;
}""",
            output="render with n = 0\nrender with n = 5",
            point="A component is called again each time its state changes.",
        ),
        Slide(
            title="The variable does not change",
            text="n is a constant for the render it belongs to. Setting it does not change it: the new value "
                 "only exists in the next render.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    setN(n + 1);
    console.log("still", n);
  }, []);
  return <p>{n}</p>;
}""",
            output="still 0",
            point="setN(x) schedules x; it never rewrites n.",
        ),
        Slide(
            title="Three sets, one render",
            text="All three lines ask for 0 + 1, because n is 0 in all of them. React also waits for the "
                 "handler to finish and renders once.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  console.log("render", n);
  useEffect(() => {
    setN(n + 1); setN(n + 1); setN(n + 1);
  }, []);
  return <p>{n}</p>;
}""",
            output="render 0\nrender 1",
            point="Several sets in one go are batched into one render.",
        ),
        Slide(
            title="Updater functions",
            text="Pass a function instead of a value and React queues it, handing each one the result of the "
                 "one before. Use this whenever the next value comes from the last.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  console.log("render", n);
  useEffect(() => {
    setN((m) => m + 1); setN((m) => m + 1); setN((m) => m + 1);
  }, []);
  return <p>{n}</p>;
}""",
            output="render 0\nrender 3",
            point="setN((m) => m + 1) always counts from the latest value.",
        ),
        Slide(
            title="Pass the handler, do not call it",
            text="onClick wants a function. onClick={hello} hands it over; onClick={hello()} calls hello while "
                 "rendering and hands over what it returns. Nothing was clicked here.",
            code=r"""export default function App() {
  function hello() { console.log("hello"); }
  return (
    <>
      <button onClick={hello}>Good</button>
      <button onClick={hello()}>Bad</button>
    </>
  );
}""",
            output="hello",
            point="onClick={fn} or onClick={() => fn(x)}, never onClick={fn()}.",
        ),
        Slide(
            title="Objects: copy, then change",
            text="The setter replaces the whole value; it does not merge. Spread the old object and override "
                 "what changed, so name survives.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [user, setUser] = useState({ name: "Ada", age: 36 });
  useEffect(() => setUser({ ...user, age: 37 }), []);
  return <p>{user.name} is {user.age}</p>;
}""",
            output="<p>Ada is 37</p>",
            point="setUser({ ...user, age: 37 }) keeps the other fields.",
        ),
        Slide(
            title="Arrays: make a new one",
            text="To add to an array in state, build a new array with spread. React sees a different array "
                 "and renders again.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [items, setItems] = useState(["tea"]);
  useEffect(() => setItems([...items, "cake"]), []);
  return <p>{items.join(" and ")}</p>;
}""",
            output="<p>tea and cake</p>",
            point="[...items, x] adds; filter removes; map changes.",
        ),
        Slide(
            title="Mutating changes nothing",
            text="push changes the old array, then setItems hands React that same array. React compares with "
                 "Object.is, sees no change and skips the render.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [items, setItems] = useState(["tea"]);
  useEffect(() => {
    items.push("cake");
    setItems(items);
  }, []);
  return <p>{items.join(" and ")}</p>;
}""",
            output="<p>tea</p>",
            point="Never mutate state; always give React a new value.",
        ),
        Slide(
            title="Each one has its own state",
            text="Every place a component is used gets its own state. Two Counters are two separate memories, "
                 "each started from its own prop.",
            code=r"""import { useState } from "react";

function Counter({ start }) {
  const [n] = useState(start);
  return <b>{n}</b>;
}

export default function App() {
  return <p><Counter start={1} /><Counter start={2} /></p>;
}""",
            output="<p><b>1</b><b>2</b></p>",
            point="State belongs to one use of a component, not to the function.",
        ),
        Slide(
            title="The start value is used once",
            text="useState(value) only reads value on the first render. Later the prop changes to second, but "
                 "Show keeps the state it already had.",
            code=r"""import { useEffect, useState } from "react";
function Show({ value }) {
  const [v] = useState(value);
  return <p>{v}</p>;
}
export default function App() {
  const [x, setX] = useState("first");
  useEffect(() => setX("second"), []);
  return <Show value={x} />;
}""",
            output="<p>first</p>",
            point="Use the prop directly unless you really need a copy.",
        ),
        Slide(
            title="Lifting state up",
            text="When two components need the same value, keep it in their parent and pass it down: the value "
                 "as a prop to one, a function that changes it to the other.",
            code=r"""import { useState } from "react";

function Label({ n }) { return <p>Total: {n}</p>; }
function Add({ onAdd }) { return <button onClick={onAdd}>Add</button>; }

export default function App() {
  const [n, setN] = useState(0);
  return <><Label n={n} /><Add onAdd={() => setN(n + 1)} /></>;
}""",
            output="<p>Total: 0</p><button>Add</button>",
            point="Shared state lives in the closest common parent.",
        ),
    ),
)
