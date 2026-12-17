"""Predict the output, in React.

Each snippet is a React module with a default export; the app runs it in real React 19 (engine.run_code hands it
to code_coach/react/runner.py) and it "prints" every console.log, one a line, or when it logs nothing, the HTML it
renders. Most of these log, because what React does and when is the thing worth predicting: how many renders, in
what order effects and cleanups run, which updates are batched, what memo and refs skip.

Every expected output was worked out by hand from React's rules, and tests/test_predict_react.py holds each one to
React itself.
"""

from __future__ import annotations

from code_coach.kata.puzzle import Puzzle, _p

REACT = "React"

_IMPORT = 'import { useEffect, useState } from "react";\n\n'


def _r(**kw) -> Puzzle:
    return _p(family=REACT, language="javascript", **kw)


REACT_PUZZLES: tuple[Puzzle, ...] = (
    _r(
        id="predict-react-and-zero",
        level=1,
        name="0 && ...",
        code=(
            'import { useEffect, useRef } from "react";\n\n'
            "export default function App() {\n"
            "  const unread = 0;\n"
            "  const box = useRef(null);\n"
            "  useEffect(() => console.log(box.current.innerHTML), []);\n"
            "  return <div ref={box}>{unread && <b>new</b>}</div>;\n"
            "}"
        ),
        expect="0",
        why=(
            "The effect logs what React put inside the div. 0 && x is 0, and React renders numbers; only "
            "true, false, null and undefined render as nothing. Write unread > 0 && ... instead."
        ),
    ),
    _r(
        id="predict-react-set-renders",
        level=1,
        name="A set means another render",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("render", n);\n'
            "  useEffect(() => setN(1), []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="render 0\nrender 1",
        why=(
            "The first render shows 0. Then the effect runs and sets n to 1, which asks React to call App "
            "again, and that second render sees 1."
        ),
    ),
    _r(
        id="predict-react-after-set",
        level=2,
        name="Reading state right after setting it",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            "  useEffect(() => {\n"
            "    setN(n + 1);\n"
            '    console.log("after set:", n);\n'
            "  }, []);\n"
            '  console.log("render", n);\n'
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="render 0\nafter set: 0\nrender 1",
        why=(
            "setN does not change n: n is a constant of the render the effect came from, still 0. The new value "
            "arrives in the next render, which happens after the effect finishes."
        ),
    ),
    _r(
        id="predict-react-three-sets",
        level=2,
        name="Three sets in a row",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("render", n);\n'
            "  useEffect(() => {\n"
            "    setN(n + 1);\n"
            "    setN(n + 1);\n"
            "    setN(n + 1);\n"
            "  }, []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="render 0\nrender 1",
        why=(
            "All three ask for 0 + 1, because n is 0 in all of them, and React batches them into one render. "
            "To add three, pass updater functions: setN(m => m + 1)."
        ),
    ),
    _r(
        id="predict-react-updaters",
        level=2,
        name="Three updaters",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("render", n);\n'
            "  useEffect(() => {\n"
            "    setN((m) => m + 1);\n"
            "    setN((m) => m + 10);\n"
            "    setN((m) => m * 2);\n"
            "  }, []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="render 0\nrender 22",
        why=(
            "Updaters are queued and each gets the one before's result: 0 + 1 is 1, + 10 is 11, * 2 is 22. "
            "They are still batched, so there is one more render, not three."
        ),
    ),
    _r(
        id="predict-react-same-value",
        level=3,
        name="Setting the value it already has",
        code=(
            _IMPORT
            + "export default function App() {\n"
            '  const [mode, setMode] = useState("light");\n'
            '  console.log("render", mode);\n'
            '  useEffect(() => setMode("light"), []);\n'
            "  return <p>{mode}</p>;\n"
            "}"
        ),
        expect="render light",
        why=(
            "React compares the new state with the old using Object.is. They are the same string, so it skips "
            "the render. The same goes for pushing into an array and setting that same array back."
        ),
    ),
    _r(
        id="predict-react-init-once",
        level=3,
        name="A lazy initial state",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(() => {\n"
            '    console.log("init");\n'
            "    return 1;\n"
            "  });\n"
            '  console.log("render", n);\n'
            "  useEffect(() => setN(2), []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="init\nrender 1\nrender 2",
        why=(
            "A function passed to useState is called only on the first render, to make the starting value. On "
            "later renders React already has the state and never calls it again."
        ),
    ),
    _r(
        id="predict-react-effect-order",
        level=3,
        name="Three levels of effects",
        code=(
            'import { useEffect } from "react";\n\n'
            "function C() {\n"
            '  console.log("render C");\n'
            '  useEffect(() => console.log("effect C"), []);\n'
            "  return <p>c</p>;\n"
            "}\n"
            "function B() {\n"
            '  console.log("render B");\n'
            '  useEffect(() => console.log("effect B"), []);\n'
            "  return <C />;\n"
            "}\n"
            "export default function A() {\n"
            '  console.log("render A");\n'
            '  useEffect(() => console.log("effect A"), []);\n'
            "  return <B />;\n"
            "}"
        ),
        expect="render A\nrender B\nrender C\neffect C\neffect B\neffect A",
        why=(
            "Rendering goes top down. Effects run once the whole tree is in the page, from the deepest child up, "
            "so a parent's effect can count on its children being ready."
        ),
    ),
    _r(
        id="predict-react-cleanup",
        level=3,
        name="Cleanup comes first",
        code=(
            _IMPORT
            + "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            "  useEffect(() => {\n"
            '    console.log("start", n);\n'
            '    return () => console.log("stop", n);\n'
            "  }, [n]);\n"
            "  useEffect(() => setN(1), []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="start 0\nstop 0\nstart 1",
        why=(
            "When n changes, React runs the old effect's cleanup before the new effect. The cleanup is a closure "
            "from the old render, so it still sees n as 0."
        ),
    ),
    _r(
        id="predict-react-layout",
        level=4,
        name="Layout effects jump the queue",
        code=(
            'import { useEffect, useLayoutEffect } from "react";\n\n'
            "export default function App() {\n"
            '  useEffect(() => console.log("effect"), []);\n'
            '  useLayoutEffect(() => console.log("layout"), []);\n'
            '  console.log("render");\n'
            "  return <p>hi</p>;\n"
            "}"
        ),
        expect="render\nlayout\neffect",
        why=(
            "The render runs first, whatever order the hooks are written in. useLayoutEffect runs straight after "
            "React changes the page, before the browser paints; useEffect runs after that."
        ),
    ),
    _r(
        id="predict-react-child-rerenders",
        level=3,
        name="A child with nothing new",
        code=(
            _IMPORT
            + "function Kid() {\n"
            '  console.log("Kid");\n'
            "  return <p>kid</p>;\n"
            "}\n"
            "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("App", n);\n'
            "  useEffect(() => setN(1), []);\n"
            "  return <Kid />;\n"
            "}"
        ),
        expect="App 0\nKid\nApp 1\nKid",
        why=(
            "When a component renders, the components it returns render too, whether or not their props changed. "
            "Kid gets no props at all and still renders twice."
        ),
    ),
    _r(
        id="predict-react-memo",
        level=4,
        name="memo",
        code=(
            'import { memo, useEffect, useState } from "react";\n\n'
            "const Kid = memo(function Kid() {\n"
            '  console.log("Kid");\n'
            "  return <p>kid</p>;\n"
            "});\n"
            "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("App", n);\n'
            "  useEffect(() => setN(1), []);\n"
            "  return <Kid />;\n"
            "}"
        ),
        expect="App 0\nKid\nApp 1",
        why=(
            "memo lets a component skip a parent's render when its props are the same as last time, compared "
            "with Object.is. Kid has no props, so after its first render it is skipped."
        ),
    ),
    _r(
        id="predict-react-memo-object",
        level=5,
        name="memo and a new object",
        code=(
            'import { memo, useEffect, useState } from "react";\n\n'
            "const Kid = memo(function Kid({ opts }) {\n"
            '  console.log("Kid", opts.size);\n'
            "  return <p>kid</p>;\n"
            "});\n"
            "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            "  useEffect(() => setN(1), []);\n"
            "  return <Kid opts={{ size: 2 }} />;\n"
            "}"
        ),
        expect="Kid 2\nKid 2",
        why=(
            "{{ size: 2 }} makes a new object every time App renders. Its contents are the same, but it is not "
            "Object.is the old one, so memo sees a changed prop and Kid renders again."
        ),
    ),
    _r(
        id="predict-react-memo-compute",
        level=4,
        name="useMemo",
        code=(
            'import { useEffect, useMemo, useState } from "react";\n\n'
            "export default function App() {\n"
            "  const [n, setN] = useState(0);\n"
            '  console.log("render", n);\n'
            "  const total = useMemo(() => {\n"
            '    console.log("compute");\n'
            "    return 40 + 2;\n"
            "  }, []);\n"
            "  useEffect(() => setN(total), []);\n"
            "  return <p>{n}</p>;\n"
            "}"
        ),
        expect="render 0\ncompute\nrender 42",
        why=(
            "useMemo runs its function during the first render and keeps the result. Its list is empty, so on the "
            "second render it hands back 42 without calling the function again."
        ),
    ),
    _r(
        id="predict-react-ref",
        level=4,
        name="A ref changes, the page does not",
        code=(
            'import { useEffect, useRef } from "react";\n\n'
            "export default function App() {\n"
            "  const seen = useRef(0);\n"
            "  const box = useRef(null);\n"
            "  useEffect(() => {\n"
            "    seen.current = 99;\n"
            "    console.log(box.current.textContent, seen.current);\n"
            "  }, []);\n"
            "  return <p ref={box}>{seen.current}</p>;\n"
            "}"
        ),
        expect="0 99",
        why=(
            "Changing ref.current does not ask for a render. The ref holds 99, but the paragraph still shows what "
            "the only render saw: 0. Use state for anything the page shows."
        ),
    ),
    _r(
        id="predict-react-strict",
        level=5,
        name="StrictMode around the app",
        code=(
            'import { StrictMode, useEffect } from "react";\n\n'
            "function Chat() {\n"
            "  useEffect(() => {\n"
            '    console.log("connect");\n'
            '    return () => console.log("disconnect");\n'
            "  }, []);\n"
            "  return <p>chat</p>;\n"
            "}\n"
            "// main.jsx hands this to createRoot(...).render()\n"
            "export default <StrictMode><Chat /></StrictMode>;"
        ),
        expect="connect\ndisconnect\nconnect",
        why=(
            "In development, StrictMode around the root mounts every component, unmounts it and mounts it again, so "
            "every effect runs, cleans up and runs again. A cleanup that undoes the effect makes that harmless."
        ),
    ),
)
