"""React Effects: a passive deck. Every `output` was worked out by hand; tests/test_slides.py mounts each example in
React 19 (tests/react_oracle.py) and requires what it logs, or else the HTML it renders, to be exactly that."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 92

DECK = Deck(
    id="react-effects",
    title="React: Effects, Refs and Context",
    language="javascript",
    blurb="useEffect and its dependency list, cleanup, the order effects run in, useRef, useMemo, memo, context, "
          "custom hooks and what StrictMode does in development.",
    slides=(
        Slide(
            title="Effects run after rendering",
            text="useEffect takes a function that React runs after the component is in the page. The render "
                 "finishes first, so the effect's line comes last.",
            code=r"""import { useEffect } from "react";

export default function App() {
  console.log("1 render");
  useEffect(() => console.log("2 effect"));
  console.log("3 still rendering");
  return <p>hi</p>;
}""",
            output="1 render\n3 still rendering\n2 effect",
            point="Render returns the picture; effects talk to the outside world.",
        ),
        Slide(
            title="No list: after every render",
            text="Without a dependency list an effect runs after every render. The second effect changes n "
                 "once, so there are two renders and two logs.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => console.log("effect, n =", n));
  useEffect(() => setN(1), []);
  return <p>{n}</p>;
}""",
            output="effect, n = 0\neffect, n = 1",
            point="useEffect(fn) runs after each render.",
        ),
        Slide(
            title="The list says when",
            text="With a list, the effect runs after the first render and again only when something in the "
                 "list has changed. other changes; n does not, so it logs once.",
            code=r"""import { useEffect, useState } from "react";

export default function App() {
  const [n] = useState(0);
  const [other, setOther] = useState(0);
  useEffect(() => console.log("n is", n), [n]);
  useEffect(() => setOther(1), []);
  return <p>{n} {other}</p>;
}""",
            output="n is 0",
            point="[] means once; [n] means whenever n changes.",
        ),
        Slide(
            title="Cleanup",
            text="An effect may return a cleanup function. Before running again React calls the old cleanup, "
                 "which still sees the old values.",
            code=r"""import { useEffect, useState } from "react";
export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log("start", n);
    return () => console.log("clean up", n);
  }, [n]);
  useEffect(() => setN(1), []);
  return <p>{n}</p>;
}""",
            output="start 0\nclean up 0\nstart 1",
            point="Undo in the cleanup what the effect set up.",
        ),
        Slide(
            title="Children's effects first",
            text="Components render from the top down, but effects run from the bottom up: a child's effect "
                 "runs before its parent's.",
            code=r"""import { useEffect } from "react";

function Child() {
  useEffect(() => console.log("child effect"), []);
  return <p>child</p>;
}
export default function App() {
  useEffect(() => console.log("parent effect"), []);
  return <Child />;
}""",
            output="child effect\nparent effect",
            point="By the time a parent's effect runs, its children are ready.",
        ),
        Slide(
            title="A ref does not render",
            text="useRef keeps a value in .current between renders, but changing it does not render again. "
                 "The ref is 5 by the end, and the page still shows 0.",
            code=r"""import { useEffect, useRef } from "react";

export default function App() {
  const clicks = useRef(0);
  useEffect(() => { clicks.current = 5; }, []);
  return <p>{clicks.current}</p>;
}""",
            output="<p>0</p>",
            point="Refs for values the screen does not show; state for what it does.",
        ),
        Slide(
            title="A ref to an element",
            text="Pass a ref to an element's ref prop and React puts the real DOM element in .current once it "
                 "is in the page, ready for focus() or measuring.",
            code=r"""import { useEffect, useRef } from "react";

export default function App() {
  const box = useRef(null);
  useEffect(() => console.log(box.current.tagName), []);
  return <input ref={box} />;
}""",
            output="INPUT",
            point="ref={box} gives you the DOM node in box.current.",
        ),
        Slide(
            title="useMemo keeps a result",
            text="useMemo runs its function on the first render and hands back the saved result until a "
                 "dependency changes. Two renders here, one computation.",
            code=r"""import { useEffect, useMemo, useState } from "react";

function double(x) { console.log("computing"); return x * 2; }
export default function App() {
  const [n, setN] = useState(0);
  const d = useMemo(() => double(4), []);
  useEffect(() => setN(1), []);
  return <p>{d} {n}</p>;
}""",
            output="computing",
            point="useMemo for slow calculations, not for everything.",
        ),
        Slide(
            title="memo skips a render",
            text="When a parent renders, its children render too. Wrapped in memo, a component skips that when "
                 "its props are the same as last time.",
            code=r"""import { memo, useEffect, useState } from "react";
const Title = memo(function Title() {
  console.log("Title renders");
  return <h1>Hi</h1>;
});
export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => setN(1), []);
  return <><Title /><p>{n}</p></>;
}""",
            output="Title renders",
            point="memo compares props with Object.is, so new objects defeat it.",
        ),
        Slide(
            title="Context passes a value down",
            text="createContext makes a value any component below can read with useContext, without passing "
                 "props through every level. Outside a provider it gives the default.",
            code=r"""import { createContext, useContext } from "react";

const Theme = createContext("light");
function Button() {
  return <button className={useContext(Theme)}>OK</button>;
}
export default function App() {
  return <><Button /><Theme value="dark"><Button /></Theme></>;
}""",
            output='<button class="light">OK</button><button class="dark">OK</button>',
            point="In React 19 the context itself is the provider: <Theme value=...>.",
        ),
        Slide(
            title="Custom hooks",
            text="A function whose name starts with use and that calls hooks is a custom hook. Each call gets "
                 "its own state, just like calling useState twice.",
            code=r"""import { useState } from "react";

function useToggle(start) {
  const [on, setOn] = useState(start);
  return [on, () => setOn(!on)];
}
export default function App() {
  const [a] = useToggle(true);
  return <p>{String(a)} {String(useToggle(false)[0])}</p>;
}""",
            output="<p>true false</p>",
            point="Custom hooks share logic, never state.",
        ),
        Slide(
            title="StrictMode in development",
            text="Wrapped around the app, StrictMode runs every effect, its cleanup, then the effect again, "
                 "only in development. A cleanup that undoes the effect makes this harmless.",
            code=r"""import { StrictMode, useEffect } from "react";

function Chat() {
  useEffect(() => {
    console.log("connect");
    return () => console.log("disconnect");
  }, []);
  return <p>chat</p>;
}
export default <StrictMode><Chat /></StrictMode>;""",
            output="connect\ndisconnect\nconnect",
            point="Seeing effects twice in development is StrictMode, not a bug.",
        ),
    ),
)
