"""React crashes: the errors a component meets on its first render or in its first effect.

Each program is a React module run in real React 19 (code_coach/react/runner.py). The message is the error React's
page threw and the line is the line of the program it was thrown from, found from the browser's stack and esbuild's
source map; both were typed out by hand and tests/test_errors.py holds them to what React really says, through
`engine_report` like every other crash. React's own invariant errors (too many re-renders, an object as a child) are
not here: they are thrown from inside React with no line of the program to blame, so they live in the React quiz.
"""

from __future__ import annotations

from code_coach.errors import Crash, _c

REACT = "React"


REACT_CRASHES: tuple[Crash, ...] = (
    _c(
        id="err-react-missing-prop",
        level=1,
        name="A list with no list",
        family=REACT,
        code=(
            "function List({ items }) {\n"
            "  return <ul>{items.map((x) => <li key={x}>{x}</li>)}</ul>;\n"
            "}\n"
            "\n"
            "export default function App() {\n"
            "  return <List />;\n"
            "}"
        ),
        message="TypeError: Cannot read properties of undefined (reading 'map')",
        line=2,
        meaning="items is undefined because App never passed an items prop",
        decoys=(
            "map cannot be used inside JSX",
            "Each <li> needs a key before map will run",
            "List has to return a fragment, not a <ul>",
        ),
        fix=(
            "A prop nobody passes is undefined, and undefined has no map. Pass it (<List items={[...]} />), or "
            "give it a default in the parameter list: function List({ items = [] })."
        ),
    ),
    _c(
        id="err-react-prop-case",
        level=2,
        name="A callback that is not there",
        family=REACT,
        code=(
            'import { useEffect } from "react";\n'
            "function Timer({ onTick }) {\n"
            "  useEffect(() => {\n"
            "    onTick(1);\n"
            "  }, []);\n"
            "  return <p>timer</p>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <Timer ontick={(n) => console.log(n)} />;\n"
            "}"
        ),
        message="TypeError: onTick is not a function",
        line=4,
        meaning="App passed ontick, and props are case-sensitive, so onTick is undefined",
        decoys=(
            "Effects cannot call functions that came from props",
            "onTick must be wrapped in useCallback first",
            "The arrow function in App returns nothing",
        ),
        fix=(
            "Prop names are JavaScript property names, so ontick and onTick are two different props. The function "
            "arrived as ontick and onTick was undefined; spell it the same on both sides."
        ),
    ),
    _c(
        id="err-react-ref-in-render",
        level=2,
        name="Measuring during render",
        family=REACT,
        code=(
            'import { useRef } from "react";\n'
            "\n"
            "export default function App() {\n"
            "  const box = useRef(null);\n"
            "  const width = box.current.offsetWidth;\n"
            "  return <div ref={box}>{width}</div>;\n"
            "}"
        ),
        message="TypeError: Cannot read properties of null (reading 'offsetWidth')",
        line=5,
        meaning="During the first render the div does not exist yet, so box.current is still null",
        decoys=(
            "useRef must be given the element, not null",
            "offsetWidth is not a property of a div",
            "A ref can only be read inside the JSX",
        ),
        fix=(
            "React fills ref.current only after the element is in the page, which is after rendering. Read it in "
            "useEffect or useLayoutEffect, and keep the measurement in state if the page has to show it."
        ),
    ),
    _c(
        id="err-react-null-state",
        level=3,
        name="Data that has not arrived",
        family=REACT,
        code=(
            'import { useState } from "react";\n'
            "\n"
            "export default function App() {\n"
            "  const [user, setUser] = useState(null);\n"
            "  return <p>Hello, {user.name}</p>;\n"
            "}"
        ),
        message="TypeError: Cannot read properties of null (reading 'name')",
        line=5,
        meaning="user starts as null, and the first render reads its name before anything sets it",
        decoys=(
            "useState cannot hold an object",
            "name is a reserved word in JSX",
            "setUser has to be called before useState",
        ),
        fix=(
            "State that will be loaded later is empty on the first render. Show something else until it arrives: "
            "if (!user) return <p>Loading...</p>; or write {user?.name}."
        ),
    ),
    _c(
        id="err-react-effect-later",
        level=4,
        name="The effect has not run yet",
        family=REACT,
        code=(
            'import { useEffect, useState } from "react";\n'
            "\n"
            "export default function App() {\n"
            "  const [data, setData] = useState({});\n"
            "  useEffect(() => setData({ items: [1, 2] }), []);\n"
            "  return <p>{data.items.length} items</p>;\n"
            "}"
        ),
        message="TypeError: Cannot read properties of undefined (reading 'length')",
        line=6,
        meaning="Effects run after rendering, so the first render sees {} with no items in it",
        decoys=(
            "useEffect must come after the return",
            "setData cannot be called from an effect",
            "An empty dependency list stops the effect from running",
        ),
        fix=(
            "The first render always uses the starting state; the effect runs after it. Start with the shape you "
            "will have, useState({ items: [] }), or guard the read: data.items?.length ?? 0."
        ),
    ),
    _c(
        id="err-react-own-throw",
        level=4,
        name="A component that refuses",
        family=REACT,
        code=(
            "function Profile({ id }) {\n"
            "  if (!id) {\n"
            '    throw new Error("Profile needs an id");\n'
            "  }\n"
            "  return <p>Profile {id}</p>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <Profile id={0} />;\n"
            "}"
        ),
        message="Error: Profile needs an id",
        line=3,
        meaning="0 is falsy, so !id is true even though an id was passed",
        decoys=(
            "App forgot to pass the id prop",
            "A component is not allowed to throw",
            "id has to be passed as a string",
        ),
        fix=(
            "!id treats 0, an empty string and NaN as missing. Check for what you really mean: "
            "if (id === undefined) or if (id == null). An Error boundary is how a page survives a throw like this."
        ),
    ),
    _c(
        id="err-react-object-map",
        level=5,
        name="map over an object",
        family=REACT,
        code=(
            "const prices = { tea: 2, cake: 3 };\n"
            "\n"
            "export default function App() {\n"
            "  return (\n"
            "    <ul>\n"
            "      {prices.map((p) => <li key={p}>{p}</li>)}\n"
            "    </ul>\n"
            "  );\n"
            "}"
        ),
        message="TypeError: prices.map is not a function",
        line=6,
        meaning="prices is a plain object, and only arrays have map",
        decoys=(
            "map needs an index as a second argument",
            "The <ul> cannot hold an expression",
            "prices has to be declared inside App",
        ),
        fix=(
            "Turn the object into an array first: Object.entries(prices).map(([name, price]) => ...) gives each "
            "key with its value, and the key makes a good React key."
        ),
    ),
    _c(
        id="err-react-no-provider",
        level=5,
        name="Context with no provider",
        family=REACT,
        code=(
            'import { createContext, useContext } from "react";\n'
            "\n"
            "const Auth = createContext();\n"
            "function Name() {\n"
            "  return <p>{useContext(Auth).user}</p>;\n"
            "}\n"
            "export default function App() {\n"
            "  return <Name />;\n"
            "}"
        ),
        message="TypeError: Cannot read properties of undefined (reading 'user')",
        line=5,
        meaning="Nothing above Name provides Auth, so useContext gives the default, which is undefined",
        decoys=(
            "useContext can only be called in App",
            "createContext needs a name",
            "user is private to the context",
        ),
        fix=(
            "Without a provider above it, useContext returns the value given to createContext, and none was given. "
            "Wrap the tree: <Auth value={{ user: 'Ada' }}><Name /></Auth>, or give createContext a sensible default."
        ),
    ),
)
