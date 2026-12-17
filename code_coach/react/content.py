"""The React questions.

Every answer was worked out by hand from React's rules, then held to
React 19 by `tests/test_react_questions.py` (see `tests/react_oracle.py`).
A probe that is blank means "the HTML App puts in the page".
"""

from __future__ import annotations

from code_coach.react import ReactQuestion

HTML_Q = "What HTML does App put in the page?"


def Q(id: str, name: str, family: str, level: int, code: str, question: str,
      answer: str, decoys: tuple[str, ...], why: str, probe: str = "") -> ReactQuestion:
    return ReactQuestion(
        id=id, name=name, family=family, level=level, code=code.strip("\n"),
        question=question, answer=answer, decoys=decoys, why=why, probe=probe.strip("\n"),
    )


JSX = "JSX"
PROPS = "Props"
STATE = "State"
EFFECTS = "Effects and refs"
RERENDERS = "Re-renders"
LISTS = "Lists and keys"
FORMS = "Forms"


QUESTIONS: tuple[ReactQuestion, ...] = (
    # ── JSX ──────────────────────────────────────────────────────────
    Q("jsx-fragment", "A fragment", JSX, 1, """
export default function App() {
  return (
    <>
      <h1>Menu</h1>
      <p>Soup</p>
    </>
  );
}
""", HTML_Q,
      "<h1>Menu</h1><p>Soup</p>",
      ("<div><h1>Menu</h1><p>Soup</p></div>",
       "<fragment><h1>Menu</h1><p>Soup</p></fragment>",
       "<h1>Menu</h1>"),
      "A component returns one thing, and <>...</> (a fragment) is a way to return several without "
      "wrapping them: the fragment itself leaves nothing in the page, only its children."),

    Q("jsx-classname", "className and htmlFor", JSX, 1, """
export default function App() {
  return <label className="big" htmlFor="name">Name</label>;
}
""", HTML_Q,
      '<label class="big" for="name">Name</label>',
      ('<label classname="big" htmlfor="name">Name</label>',
       '<label className="big" htmlFor="name">Name</label>',
       '<label class="big">Name</label>'),
      "JSX is JavaScript, where class and for are reserved words, so React spells the attributes "
      "className and htmlFor and writes them to the page as the real HTML class and for."),

    Q("jsx-zero", "0 && ...", JSX, 2, """
export default function App() {
  const unread = 0;
  return <div>{unread && <span>New mail</span>}</div>;
}
""", HTML_Q,
      "<div>0</div>",
      ("<div></div>", "<div><span>New mail</span></div>", "<div>false</div>"),
      "a && b gives a when a is falsy, so the braces hold the number 0, and React renders numbers. "
      "Only true, false, null and undefined render as nothing. Write unread > 0 && ... instead."),

    Q("jsx-nothing", "What renders as nothing", JSX, 2, """
export default function App() {
  return (
    <p>
      {true}{false}{null}{undefined}{"ok"}{1 + 1}
    </p>
  );
}
""", HTML_Q,
      "<p>ok2</p>",
      ("<p>truefalsenullundefinedok2</p>", "<p>truefalseok2</p>", "<p>ok1 + 1</p>"),
      "Booleans, null and undefined render as nothing at all, so a condition can sit in the JSX. "
      "Strings and numbers render as text, and {1 + 1} is evaluated first: 2."),

    Q("jsx-array", "An array of strings", JSX, 2, """
export default function App() {
  return <p>{["a", "b", "c"]}</p>;
}
""", HTML_Q,
      "<p>abc</p>",
      ("<p>a,b,c</p>", '<p>["a","b","c"]</p>', "<p>a b c</p>"),
      "An array in JSX renders each item one after another, with nothing between them. It is not "
      "turned into a string the way String(array) would, which is where a,b,c comes from."),

    Q("jsx-escape", "A string holding tags", JSX, 2, """
export default function App() {
  const bio = "<b>bold</b>";
  return <p>{bio}</p>;
}
""", "What text does the paragraph show on screen?",
      "<b>bold</b>",
      ("bold", "{bio}", "&lt;b&gt;bold&lt;/b&gt;"),
      "React puts a string in the page as text, never as HTML, so the tags show as typed and "
      "nothing turns bold. That is what keeps user input from injecting markup.",
      probe="return read('p');"),

    Q("jsx-style", "A style object", JSX, 3, """
export default function App() {
  return <p style={{ fontSize: 12, marginTop: "1em" }}>Hi</p>;
}
""", HTML_Q,
      '<p style="font-size: 12px; margin-top: 1em;">Hi</p>',
      ('<p style="font-size: 12; margin-top: 1em;">Hi</p>',
       '<p style="fontSize: 12px; marginTop: 1em;">Hi</p>',
       '<p style="[object Object]">Hi</p>'),
      "style takes an object with camelCase names. React sets each one as a CSS property, and "
      "a plain number on a length property such as fontSize gets px added."),

    Q("jsx-lowercase", "A lowercase component", JSX, 3, """
function badge() {
  return <span>VIP</span>;
}

export default function App() {
  return <div><badge /></div>;
}
""", HTML_Q,
      "<div><badge></badge></div>",
      ("<div><span>VIP</span></div>", "<div></div>", "<div>badge</div>"),
      "A JSX tag that starts with a lowercase letter is an HTML element name, so <badge /> makes "
      "an element called badge and never calls the function. Components must start with a capital."),

    # ── Props ────────────────────────────────────────────────────────
    Q("props-default", "A default prop", PROPS, 1, """
function Hello({ name = "friend" }) {
  return <p>Hi {name}</p>;
}

export default function App() {
  return (
    <>
      <Hello />
      <Hello name="Sam" />
      <Hello name={null} />
    </>
  );
}
""", HTML_Q,
      "<p>Hi friend</p><p>Hi Sam</p><p>Hi </p>",
      ("<p>Hi friend</p><p>Hi Sam</p><p>Hi friend</p>",
       "<p>Hi friend</p><p>Hi Sam</p><p>Hi null</p>",
       "<p>Hi undefined</p><p>Hi Sam</p><p>Hi </p>"),
      "A destructuring default is used only when the prop is undefined. null is a value, so the "
      "third Hello gets null, and null renders as nothing."),

    Q("props-children", "children", PROPS, 2, """
function Card({ title, children }) {
  return (
    <section>
      <h2>{title}</h2>
      {children}
    </section>
  );
}

export default function App() {
  return (
    <Card title="Tip">
      <p>Drink water</p>
    </Card>
  );
}
""", HTML_Q,
      "<section><h2>Tip</h2><p>Drink water</p></section>",
      ("<section><h2>Tip</h2></section>",
       "<section><p>Drink water</p><h2>Tip</h2></section>",
       '<card title="Tip"><p>Drink water</p></card>'),
      "What sits between a component's opening and closing tags arrives as its children prop, "
      "and goes wherever the component puts {children}."),

    Q("props-string", "A prop in quotes", PROPS, 2, """
function Price({ amount }) {
  return <p>{amount + 1}</p>;
}

export default function App() {
  return <Price amount="2" />;
}
""", HTML_Q,
      "<p>21</p>",
      ("<p>3</p>", "<p>NaN</p>", "<p>2 + 1</p>"),
      'A prop in quotes is a string, so amount is "2" and "2" + 1 joins strings. Pass a number '
      "with braces: amount={2}."),

    Q("props-bare", "A prop with no value", PROPS, 2, """
function Toggle({ on }) {
  return <p>{on ? "on" : "off"} {typeof on}</p>;
}

export default function App() {
  return <Toggle on />;
}
""", "What text does Toggle show?",
      "on boolean",
      ("off undefined", "on string", "off string"),
      "Writing a prop's name alone, like on, is short for on={true}, the same as an HTML "
      "attribute with no value.",
      probe="return text();"),

    Q("props-spread", "Spread, then a prop", PROPS, 3, """
function Link(props) {
  const base = { href: "/home", title: "Home" };
  return <a {...base} {...props}>Go</a>;
}

export default function App() {
  return <Link title="Back" />;
}
""", HTML_Q,
      '<a href="/home" title="Back">Go</a>',
      ('<a href="/home" title="Home">Go</a>',
       '<a title="Back">Go</a>',
       '<a href="/home" title="Home" title="Back">Go</a>'),
      "Spreads apply left to right, like object spread: a later title replaces an earlier one, "
      "and the href from base is kept because props has none."),

    # ── State ────────────────────────────────────────────────────────
    Q("state-three-sets", "Three sets in one click", STATE, 2, """
import { useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  function add() {
    setN(n + 1);
    setN(n + 1);
    setN(n + 1);
  }
  return <button onClick={add}>{n}</button>;
}
""", "You click the button once. What does it show?",
      "1",
      ("3", "0", "2"),
      "n is a constant for this render: it is 0 in all three lines, so each one asks for 0 + 1. "
      "State only changes on the next render.",
      probe='await click("0"); return text();'),

    Q("state-updater", "Three updaters", STATE, 2, """
import { useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  function add() {
    setN((m) => m + 1);
    setN((m) => m + 1);
    setN((m) => m + 1);
  }
  return <button onClick={add}>{n}</button>;
}
""", "You click the button once. What does it show?",
      "3",
      ("1", "0", "6"),
      "An updater function is queued and given the result of the one before it: 0 to 1 to 2 "
      "to 3. Use one whenever the new state is worked out from the old.",
      probe='await click("0"); return text();'),

    Q("state-stale-log", "Logging right after setting", STATE, 2, """
import { useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  function add() {
    setN(n + 1);
    console.log(n);
  }
  return <button onClick={add}>{n}</button>;
}
""", "You click the button twice. What has been logged?",
      "0, 1",
      ("1, 2", "0, 0", "1, 1"),
      "Setting state does not change the variable you are holding: it asks for a new render, in "
      "which n will be the new value. Each click's handler logs the n of the render it came from.",
      probe='await click("0"); await click("1"); return said();'),

    Q("state-mixed", "A value, then an updater", STATE, 3, """
import { useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  function add() {
    setN(n + 5);
    setN((m) => m + 1);
  }
  return <button onClick={add}>{n}</button>;
}
""", "You click the button once. What does it show?",
      "6",
      ("1", "5", "11"),
      "The queue runs in order: set it to 0 + 5, then the updater gets that 5 and adds 1.",
      probe='await click("0"); return text();'),

    Q("state-mixed-2", "An updater, then a value", STATE, 4, """
import { useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  function add() {
    setN((m) => m + 1);
    setN(n + 5);
  }
  return <button onClick={add}>{n}</button>;
}
""", "You click the button once. What does it show?",
      "5",
      ("6", "1", "7"),
      "The updater makes 1, but then setN(n + 5) replaces it with 0 + 5: a plain value ignores "
      "whatever was queued before it.",
      probe='await click("0"); return text();'),

    Q("state-object", "Setting part of an object", STATE, 3, """
import { useState } from "react";

export default function App() {
  const [user, setUser] = useState({ name: "Ana", age: 30 });
  return (
    <>
      <p>Name: {user.name}. Age: {user.age}.</p>
      <button onClick={() => setUser({ name: "Bo" })}>Rename</button>
    </>
  );
}
""", "You click Rename. What does the paragraph say?",
      "Name: Bo. Age: .",
      ("Name: Bo. Age: 30.", "Name: Ana. Age: 30.", "Name: Bo. Age: undefined."),
      "A useState setter replaces the whole value; it does not merge like a class component's "
      "setState. age is now undefined, which renders as nothing. Write setUser({ ...user, name: \"Bo\" }).",
      probe='await click("Rename"); return read("p");'),

    Q("state-mutate", "Pushing into state", STATE, 4, """
import { useState } from "react";

export default function App() {
  const [items, setItems] = useState(["milk"]);
  function add() {
    items.push("eggs");
    setItems(items);
  }
  return (
    <>
      <p>{items.length} items</p>
      <button onClick={add}>Add</button>
    </>
  );
}
""", "You click Add once. What does the paragraph say?",
      "1 items",
      ("2 items", "0 items", "eggs items"),
      "React compares the new state with the old using Object.is. It is the same array, so "
      "nothing renders again, even though the array now holds two items. Make a new one: "
      "setItems([...items, \"eggs\"]).",
      probe='await click("Add"); return read("p");'),

    Q("state-key-reset", "Changing a key", STATE, 4, """
import { useState } from "react";

function Counter() {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}

export default function App() {
  const [who, setWho] = useState("Ana");
  return (
    <>
      <Counter key={who} />
      <button onClick={() => setWho("Bo")}>Switch</button>
    </>
  );
}
""", "You click the counter twice, then Switch. What does the counter show?",
      "0",
      ("2", "3", "1"),
      "A different key means a different component to React: the old Counter and its state are "
      "thrown away and a new one starts at 0. Changing a key is how you reset a component on purpose.",
      probe='await click("0"); await click("1"); await click("Switch"); return read("button");'),

    Q("state-same-spot", "Same component, same spot", STATE, 4, """
import { useState } from "react";

function Counter() {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}

export default function App() {
  const [who, setWho] = useState("Ana");
  return (
    <>
      {who === "Ana" ? <Counter /> : <Counter />}
      <button onClick={() => setWho("Bo")}>Switch</button>
    </>
  );
}
""", "You click the counter twice, then Switch. What does the counter show?",
      "2",
      ("0", "3", "1"),
      "State belongs to a position in the tree, not to a line of JSX. Both branches put a Counter "
      "in the same spot with no key, so React keeps the one it has, state and all.",
      probe='await click("0"); await click("1"); await click("Switch"); return read("button");'),

    # ── Effects and refs ─────────────────────────────────────────────
    Q("eff-order", "Whose effect runs first", EFFECTS, 3, """
import { useEffect } from "react";

function Child() {
  console.log("render Child");
  useEffect(() => console.log("effect Child"), []);
  return <p>child</p>;
}

export default function App() {
  console.log("render App");
  useEffect(() => console.log("effect App"), []);
  return <Child />;
}
""", "What is logged when App first appears?",
      "render App, render Child, effect Child, effect App",
      ("render App, effect App, render Child, effect Child",
       "render App, render Child, effect App, effect Child",
       "render Child, render App, effect Child, effect App"),
      "Rendering goes top down, parent before child. Effects run after the whole tree is in the "
      "page, children first, so a parent's effect can rely on its children being ready.",
      probe="return said();"),

    Q("eff-every-render", "An effect with no list", EFFECTS, 3, """
import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log("effect", n);
  });
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
""", "You click the button twice. What has been logged?",
      "effect 0, effect 1, effect 2",
      ("effect 0", "effect 1, effect 2", "effect 0, effect 2"),
      "With no dependency list an effect runs after every render: the first one, then one per click.",
      probe='await click("0"); await click("1"); return said();'),

    Q("eff-cleanup", "Cleanup before the next effect", EFFECTS, 4, """
import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log("on", n);
    return () => console.log("off", n);
  }, [n]);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
""", "You click the button once. What has been logged?",
      "on 0, off 0, on 1",
      ("on 0, on 1, off 1", "on 0, off 1, on 1", "on 0, on 1"),
      "When a dependency changes, React first runs the old effect's cleanup, which still sees the "
      "old n (it closed over it), then runs the new effect.",
      probe='await click("0"); return said();'),

    Q("eff-empty-list", "An empty list", EFFECTS, 4, """
import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log("saw", n);
  }, []);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
""", "You click the button three times. What has been logged?",
      "saw 0",
      ("saw 0, saw 1, saw 2, saw 3", "saw 3", "saw 0, saw 3"),
      "An empty dependency list means: run after the first render only. The button still counts, "
      "but the effect never runs again.",
      probe='await click("0"); await click("1"); await click("2"); return said();'),

    Q("eff-strict", "StrictMode in development", EFFECTS, 4, """
import { StrictMode, useEffect } from "react";

function Clock() {
  useEffect(() => {
    console.log("start");
    return () => console.log("stop");
  }, []);
  return <p>tick</p>;
}

// main.jsx hands this to createRoot(...).render()
export default (
  <StrictMode>
    <Clock />
  </StrictMode>
);
""", "In a development build, what is logged when the app first appears?",
      "start, stop, start",
      ("start", "start, start", "start, stop"),
      "In development, StrictMode mounts each component, unmounts it and mounts it again, to show "
      "up effects whose cleanup does not undo them. It wraps the root, as here; a production build "
      "logs start once.",
      probe="return said();"),

    Q("eff-layout", "useLayoutEffect and useEffect", EFFECTS, 5, """
import { useEffect, useLayoutEffect } from "react";

export default function App() {
  useEffect(() => console.log("effect"), []);
  useLayoutEffect(() => console.log("layout"), []);
  return <p>hello</p>;
}
""", "What is logged when App first appears?",
      "layout, effect",
      ("effect, layout", "layout", "effect"),
      "useLayoutEffect runs straight after React changes the page, before the browser paints; "
      "useEffect runs later. The order they are written in does not change that.",
      probe="return said();"),

    Q("ref-count", "Counting in a ref", EFFECTS, 3, """
import { useRef } from "react";

export default function App() {
  const clicks = useRef(0);
  return (
    <button onClick={() => { clicks.current += 1; }}>
      Clicked {clicks.current}
    </button>
  );
}
""", "You click the button three times. What does it say?",
      "Clicked 0",
      ("Clicked 3", "Clicked 1", "Clicked NaN"),
      "A ref keeps a value between renders, but changing ref.current does not ask for a render. "
      "clicks.current is 3, and the screen never hears of it. Use state for what is shown.",
      probe='for (let i = 0; i < 3; i++) await click("Clicked 0"); return read("button");'),

    # ── Re-renders ───────────────────────────────────────────────────
    Q("rr-child", "A child with no props", RERENDERS, 3, """
import { useState } from "react";

function Label() {
  console.log("Label");
  return <p>Total</p>;
}

export default function App() {
  const [n, setN] = useState(0);
  return (
    <>
      <Label />
      <button onClick={() => setN(n + 1)}>{n}</button>
    </>
  );
}
""", "You click the button twice. How many times has Label rendered?",
      "3",
      ("1", "2", "0"),
      "When a component renders, every component it returns renders too, props changed or not: "
      "once at the start and once per click.",
      probe='await click("0"); await click("1"); return String(logs.length);'),

    Q("rr-memo", "memo", RERENDERS, 4, """
import { memo, useState } from "react";

const Label = memo(function Label() {
  console.log("Label");
  return <p>Total</p>;
});

export default function App() {
  const [n, setN] = useState(0);
  return (
    <>
      <Label />
      <button onClick={() => setN(n + 1)}>{n}</button>
    </>
  );
}
""", "You click the button twice. How many times has Label rendered?",
      "1",
      ("3", "2", "0"),
      "memo makes a component skip a parent's render when every prop is the same as last time "
      "(compared with Object.is). Label has no props, so it renders only once.",
      probe='await click("0"); await click("1"); return String(logs.length);'),

    Q("rr-memo-object", "memo and an inline object", RERENDERS, 5, """
import { memo, useState } from "react";

const Label = memo(function Label({ style }) {
  console.log("Label");
  return <p style={style}>Total</p>;
});

export default function App() {
  const [n, setN] = useState(0);
  return (
    <>
      <Label style={{ color: "red" }} />
      <button onClick={() => setN(n + 1)}>{n}</button>
    </>
  );
}
""", "You click the button twice. How many times has Label rendered?",
      "3",
      ("1", "2", "0"),
      "{{ color: \"red\" }} builds a new object on every render of App, and a new object is never "
      "Object.is the old one, so memo sees a changed prop each time. Move it out or use useMemo.",
      probe='await click("0"); await click("1"); return String(logs.length);'),

    Q("rr-memo-callback", "memo and useCallback", RERENDERS, 5, """
import { memo, useCallback, useState } from "react";

const Pick = memo(function Pick({ onPick }) {
  console.log("Pick");
  return <button onClick={onPick}>Pick</button>;
});

export default function App() {
  const [n, setN] = useState(0);
  const pick = useCallback(() => {}, []);
  return (
    <>
      <Pick onPick={pick} />
      <button onClick={() => setN(n + 1)}>{n}</button>
    </>
  );
}
""", "You click the number button twice. How many times has Pick rendered?",
      "1",
      ("3", "2", "0"),
      "useCallback with an empty list hands back the same function every render, so memo sees "
      "the same onPick and Pick skips. Without useCallback it would be a new function each time.",
      probe='await click("0"); await click("1"); return String(logs.length);'),

    # ── Lists and keys ───────────────────────────────────────────────
    Q("list-map", "map to list items", LISTS, 1, """
const fruits = ["apple", "pear"];

export default function App() {
  return (
    <ul>
      {fruits.map((f) => <li key={f}>{f}</li>)}
    </ul>
  );
}
""", HTML_Q,
      "<ul><li>apple</li><li>pear</li></ul>",
      ('<ul><li key="apple">apple</li><li key="pear">pear</li></ul>',
       "<ul>apple,pear</ul>",
       "<ul><li>apple,pear</li></ul>"),
      "map turns each string into an <li>, and the array of them renders in order. key is for "
      "React's own bookkeeping: it never reaches the page."),

    Q("list-index-key", "Index as key", LISTS, 5, """
import { useState } from "react";

export default function App() {
  const [names, setNames] = useState(["Ana", "Bo"]);
  return (
    <>
      {names.map((name, i) => (
        <label key={i}>
          {name} <input aria-label={name} />
        </label>
      ))}
      <button onClick={() => setNames(["Cy", ...names])}>Add Cy</button>
    </>
  );
}
""", "You type a note in Ana's box, then click Add Cy. Whose box now holds the note?",
      "Cy",
      ("Ana", "Bo", "Nobody's: it is cleared"),
      "With the index as key, the first label is key 0 before and after. React keeps that element "
      "and its input, the note included, and only changes its text to Cy. Ana's name moves down, "
      "her note does not.",
      probe="""
await type("Ana", "note");
await click("Add Cy");
const hit = [...box.querySelectorAll("label")].find((l) => l.querySelector("input").value === "note");
return hit ? hit.textContent.trim() : "Nobody's: it is cleared";
"""),

    Q("list-id-key", "A real key", LISTS, 5, """
import { useState } from "react";

export default function App() {
  const [names, setNames] = useState(["Ana", "Bo"]);
  return (
    <>
      {names.map((name) => (
        <label key={name}>
          {name} <input aria-label={name} />
        </label>
      ))}
      <button onClick={() => setNames(["Cy", ...names])}>Add Cy</button>
    </>
  );
}
""", "You type a note in Ana's box, then click Add Cy. Whose box now holds the note?",
      "Ana",
      ("Cy", "Bo", "Nobody's: it is cleared"),
      "Keyed by name, React knows the Ana label is the same one, just moved down, so it moves "
      "the element and its input with it. Cy gets a new, empty box.",
      probe="""
await type("Ana", "note");
await click("Add Cy");
const hit = [...box.querySelectorAll("label")].find((l) => l.querySelector("input").value === "note");
return hit ? hit.textContent.trim() : "Nobody's: it is cleared";
"""),

    # ── Forms ────────────────────────────────────────────────────────
    Q("form-controlled", "A controlled input", FORMS, 2, """
import { useState } from "react";

export default function App() {
  const [text, setText] = useState("");
  return (
    <input
      aria-label="name"
      value={text}
      onChange={(e) => setText(e.target.value.toUpperCase())}
    />
  );
}
""", "You type abc. What does the box hold?",
      "ABC",
      ("abc", "", "aBC"),
      "With value={text} the box shows whatever the state says. onChange gets what was typed, "
      "stores it upper-cased, and the box is redrawn from the state.",
      probe='await type("name", "abc"); return read("input");'),

    Q("form-no-onchange", "value with no onChange", FORMS, 4, """
export default function App() {
  return <input aria-label="name" value="Ana" />;
}
""", "You type Bob over it. What does the box hold?",
      "Ana",
      ("Bob", "", "AnaBob"),
      "value makes the input controlled: React puts Ana back after every keystroke, and with no "
      "onChange nothing ever changes it. Use defaultValue for a box React should only fill once.",
      probe='await type("name", "Bob"); return read("input");'),
)
