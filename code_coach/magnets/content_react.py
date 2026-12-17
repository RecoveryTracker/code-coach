"""The code magnet puzzles in React.

The same puzzle as the other languages: the lines of a working program,
jumbled, to be put back in an order that prints the right thing. A React
magnet is a module with a default export, so the engine runs it through the
React runner (code_coach/react/runner.py): it is rendered in a real browser
with React 19, and what it "prints" is its console.log lines, or the page's
HTML when it logs nothing. In JSX the order of the lines is the order of the
page, so a misplaced `<li>` is a wrong answer you can see.

The expected output beside each was typed by a person and is held to what
React renders by tests/test_magnets_react.py.
"""

from __future__ import annotations

from code_coach.magnets import Magnet, _m

FAMILY = "React"


def _r(**kw) -> Magnet:
    return _m(family=FAMILY, language="javascript", **kw)


REACT_MAGNETS: tuple[Magnet, ...] = (
    _r(
        id="magnet-react-greeting",
        name="A component and a prop",
        level=1,
        plan=(("A component that takes a prop", 3), ("The app uses it", 3)),
        note=(
            "A component is a function that takes one object, its props, and "
            "returns JSX. `{ name }` unpacks the prop; `{name}` inside the JSX "
            "puts its value on the page. The JSX lines belong inside their "
            "function, after the line that opens it."
        ),
        code=(
            "function Greeting({ name }) {\n"
            "  return <p>Hello, {name}</p>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <Greeting name=\"Ada\" />;\n"
            "}"
        ),
        expect="<p>Hello, Ada</p>",
    ),
    _r(
        id="magnet-react-list",
        name="A list from an array",
        level=1,
        plan=(("The data", 1), ("Render one item per entry", 7)),
        note=(
            "`map` turns each entry into an `<li>`, and each one needs a `key` "
            "React can tell apart. The braces `{...}` go inside the `<ul>`: the "
            "items are the list's children, so they sit between its tags."
        ),
        code=(
            "const fruits = [\"apple\", \"pear\", \"plum\"];\n"
            "export default function App() {\n"
            "  return (\n"
            "    <ul>\n"
            "      {fruits.map((f) => <li key={f}>{f}</li>)}\n"
            "    </ul>\n"
            "  );\n"
            "}"
        ),
        expect="<ul><li>apple</li><li>pear</li><li>plum</li></ul>",
    ),
    _r(
        id="magnet-react-children",
        name="A wrapper with children",
        level=2,
        plan=(("A card that shows a title and whatever it wraps", 8),
              ("Wrap a paragraph in it", 3)),
        note=(
            "Whatever you put between `<Card>` and `</Card>` arrives as the "
            "`children` prop. The card decides where it goes: here after the "
            "heading, so `{children}` comes after the `<h2>` line."
        ),
        code=(
            "function Card({ title, children }) {\n"
            "  return (\n"
            "    <section>\n"
            "      <h2>{title}</h2>\n"
            "      {children}\n"
            "    </section>\n"
            "  );\n"
            "}\n"
            "export default function App() {\n"
            "  return <Card title=\"Tips\"><p>Drink water</p></Card>;\n"
            "}"
        ),
        expect="<section><h2>Tips</h2><p>Drink water</p></section>",
    ),
    _r(
        id="magnet-react-early-return",
        name="An early return",
        level=2,
        plan=(("A badge with a special case first", 6), ("Show two badges", 3)),
        note=(
            "A component can return early, like any function. The `if` has to "
            "come before the general `return`: once a function returns, the "
            "lines after it never run, so the special case would never be seen."
        ),
        code=(
            "function Badge({ count }) {\n"
            "  if (count === 0) {\n"
            "    return <span>none</span>;\n"
            "  }\n"
            "  return <span>{count} new</span>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <div><Badge count={0} /><Badge count={3} /></div>;\n"
            "}"
        ),
        expect="<div><span>none</span><span>3 new</span></div>",
    ),
    _r(
        id="magnet-react-default-prop",
        name="A default prop",
        level=2,
        plan=(("A button with a default label", 3), ("Two buttons, one with its own label", 8)),
        note=(
            "`label = \"OK\"` is a plain JavaScript default: it is used when the "
            "prop is not passed at all. `className` is JSX's name for the "
            "`class` attribute. The two buttons appear in the order their lines "
            "do."
        ),
        code=(
            "function Button({ label = \"OK\", kind }) {\n"
            "  return <button className={kind}>{label}</button>;\n"
            "}\n"
            "export default function App() {\n"
            "  return (\n"
            "    <div>\n"
            "      <Button kind=\"main\" />\n"
            "      <Button label=\"Cancel\" kind=\"plain\" />\n"
            "    </div>\n"
            "  );\n"
            "}"
        ),
        expect='<div><button class="main">OK</button><button class="plain">Cancel</button></div>',
    ),
    _r(
        id="magnet-react-filter",
        name="Filter, then map",
        level=2,
        plan=(("The tasks", 5), ("Keep the ones not done and list them", 4)),
        note=(
            "Work out what to show with plain JavaScript first, then render it. "
            "`left` must be made before the `return` reads it: a `const` used "
            "above its own line is a ReferenceError."
        ),
        code=(
            "const tasks = [\n"
            "  { id: 1, text: \"wash\", done: true },\n"
            "  { id: 2, text: \"cook\", done: false },\n"
            "  { id: 3, text: \"read\", done: false },\n"
            "];\n"
            "export default function App() {\n"
            "  const left = tasks.filter((t) => !t.done);\n"
            "  return <ol>{left.map((t) => <li key={t.id}>{t.text}</li>)}</ol>;\n"
            "}"
        ),
        expect="<ol><li>cook</li><li>read</li></ol>",
    ),
    _r(
        id="magnet-react-render-order",
        name="Who renders first, whose effect runs first",
        level=3,
        plan=(("The import", 1), ("A child that logs", 5), ("The app that logs and renders the child", 5)),
        note=(
            "Rendering goes from the top down: the app renders, then its child. "
            "Effects run after the page is updated, from the bottom up: the "
            "child's effect, then the app's. So the logs come out render app, "
            "render child, child effect, app effect."
        ),
        code=(
            "import { useEffect } from \"react\";\n"
            "function Child() {\n"
            "  console.log(\"render child\");\n"
            "  useEffect(() => console.log(\"child effect\"), []);\n"
            "  return null;\n"
            "}\n"
            "export default function App() {\n"
            "  console.log(\"render app\");\n"
            "  useEffect(() => console.log(\"app effect\"), []);\n"
            "  return <Child />;\n"
            "}"
        ),
        expect="render app\nrender child\nchild effect\napp effect",
    ),
    _r(
        id="magnet-react-state-update",
        name="State set from an effect",
        level=3,
        plan=(("The import", 1), ("State, an effect that changes it, and a render", 8)),
        note=(
            "`useState(1)` gives the first value and a setter. The effect runs "
            "after the first render and asks for a new value, so the component "
            "renders again: render 1, then render 11. The state has to exist "
            "before the effect and the log can use it."
        ),
        code=(
            "import { useEffect, useState } from \"react\";\n"
            "export default function App() {\n"
            "  const [n, setN] = useState(1);\n"
            "  useEffect(() => {\n"
            "    setN((x) => x + 10);\n"
            "  }, []);\n"
            "  console.log(\"render\", n);\n"
            "  return <b>{n}</b>;\n"
            "}"
        ),
        expect="render 1\nrender 11",
    ),
    _r(
        id="magnet-react-ref-node",
        name="A ref to a DOM node",
        level=3,
        plan=(("The import", 1), ("A ref, an effect that reads it, its element", 7)),
        note=(
            "`useRef(null)` makes a box; `ref={box}` asks React to put the "
            "`<h1>` in it. During render the box is still empty - it is filled "
            "when the page is updated - so it is read in an effect, which runs "
            "after that."
        ),
        code=(
            "import { useEffect, useRef } from \"react\";\n"
            "export default function App() {\n"
            "  const box = useRef(null);\n"
            "  useEffect(() => {\n"
            "    console.log(box.current.tagName, box.current.textContent);\n"
            "  }, []);\n"
            "  return <h1 ref={box}>Hi</h1>;\n"
            "}"
        ),
        expect="H1 Hi",
    ),
    _r(
        id="magnet-react-context",
        name="Context with and without a provider",
        level=3,
        plan=(("Make a context with a default", 2), ("A label that reads it", 3),
              ("One label outside the provider, one inside", 6)),
        note=(
            "`createContext(\"light\")` sets the value a reader gets when no "
            "provider is above it. The second label sits inside the provider, "
            "so it reads \"dark\". The context must be created before any "
            "component uses it."
        ),
        code=(
            "import { createContext, useContext } from \"react\";\n"
            "const Theme = createContext(\"light\");\n"
            "function Label() {\n"
            "  return <i>{useContext(Theme)}</i>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <p>\n"
            "    <Label />\n"
            "    <Theme.Provider value=\"dark\"><Label /></Theme.Provider>\n"
            "  </p>;\n"
            "}"
        ),
        expect="<p><i>light</i><i>dark</i></p>",
    ),
    _r(
        id="magnet-react-reducer",
        name="A reducer",
        level=4,
        plan=(("The import", 1), ("A reducer that adds one for each add", 3),
              ("Use it, dispatch twice, show the count", 8)),
        note=(
            "`useReducer(reducer, 5)` starts at 5. Each `dispatch` queues an "
            "action, and React feeds them through the reducer one after the "
            "other, so two adds give 7 - not 6, which is what two "
            "`setCount(count + 1)` calls would give."
        ),
        code=(
            "import { useEffect, useReducer } from \"react\";\n"
            "function reducer(count, action) {\n"
            "  return action === \"add\" ? count + 1 : 0;\n"
            "}\n"
            "export default function App() {\n"
            "  const [count, dispatch] = useReducer(reducer, 5);\n"
            "  useEffect(() => {\n"
            "    dispatch(\"add\");\n"
            "    dispatch(\"add\");\n"
            "  }, []);\n"
            "  return <p>{count}</p>;\n"
            "}"
        ),
        expect="<p>7</p>",
    ),
    _r(
        id="magnet-react-cleanup",
        name="An effect cleans up before it runs again",
        level=4,
        plan=(("The import", 1), ("A ticker that starts and stops for its id", 6),
              ("The app changes the id once", 5)),
        note=(
            "An effect with `[id]` runs again when `id` changes, and before it "
            "does React calls the function the last run returned. So: start 1, "
            "then the app's effect changes the id, then stop 1 and start 2. The "
            "cleanup is the `return` INSIDE the effect, after its own work."
        ),
        code=(
            "import { useEffect, useState } from \"react\";\n"
            "function Ticker({ id }) {\n"
            "  useEffect(() => {\n"
            "    console.log(\"start\", id);\n"
            "    return () => console.log(\"stop\", id);\n"
            "  }, [id]);\n"
            "}\n"
            "export default function App() {\n"
            "  const [id, setId] = useState(1);\n"
            "  useEffect(() => setId(2), []);\n"
            "  return <Ticker id={id} />;\n"
            "}"
        ),
        expect="start 1\nstop 1\nstart 2",
    ),
    _r(
        id="magnet-react-custom-hook",
        name="A custom hook",
        level=4,
        plan=(("The import", 1), ("A hook that keeps a list and a way to add to it", 4),
              ("Use it: add twice, then show the list", 5)),
        note=(
            "A custom hook is a function whose name starts with `use` and that "
            "calls other hooks. Each component that calls it gets its own state. "
            "The updater form `(xs) => [...xs, item]` sees the previous add, so "
            "both items land."
        ),
        code=(
            "import { useEffect, useState } from \"react\";\n"
            "function useList() {\n"
            "  const [items, setItems] = useState([]);\n"
            "  return [items, (item) => setItems((xs) => [...xs, item])];\n"
            "}\n"
            "export default function App() {\n"
            "  const [items, add] = useList();\n"
            "  useEffect(() => [\"milk\", \"eggs\"].forEach(add), []);\n"
            "  console.log(items.join(\", \") || \"empty\");\n"
            "}"
        ),
        expect="empty\nmilk, eggs",
    ),
)
