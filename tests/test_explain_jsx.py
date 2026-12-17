"""Explain my code for React (code_coach/explain_jsx.py): coverage, the rows that matter, and every FACT held to React.

- Coverage: every line of every piece of React code in Code Coach (tests/jsx_corpus.py) gets a row of its own, never
  the FALLBACK row, and no JSX tag is read as a comparison (the JavaScript reader's old mistake).
- Rows: hand-written expectations for the lines that are easy to get wrong (a call written in onClick, an effect's
  list read from the line that closes it, an object literal, nested tags, the 0 warning).
- FACTS: each sentence about how React behaves is a program run in real React in headless Chrome, with the expected
  result worked out by hand here. A fact with no check fails the test.
- The reader never raises, on junk or on lines cut from real code.
"""

from __future__ import annotations

import functools
import random
import re
import time
import unittest

from code_coach import explain_jsx as X
from code_coach.react import runner
from tests.jsx_corpus import corpus

HOOKS = 'import { useEffect, useMemo, useReducer, useRef, useState } from "react";\n'

#: fact key -> [(program, probe, expected)]. Expected values are worked out by hand from React's documented rules.
CHECKS: dict[str, list[tuple[str, str, str]]] = {
    "effect_every": [(HOOKS + """export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => { console.log("effect " + n); });
  return <button onClick={() => setN(n + 1)}>+</button>;
}""", 'await click("+"); await click("+"); return said();', "effect 0, effect 1, effect 2")],
    "effect_once": [(HOOKS + """export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => { console.log("effect " + n); }, []);
  return <button onClick={() => setN(n + 1)}>+</button>;
}""", 'await click("+"); await click("+"); return said();', "effect 0")],
    "effect_deps": [(HOOKS + """export default function App() {
  const [a, setA] = useState(0);
  const [b, setB] = useState(0);
  useEffect(() => { console.log("a " + a); }, [a]);
  return <><button onClick={() => setA(a + 1)}>a</button><button onClick={() => setB(b + 1)}>b</button></>;
}""", 'await click("b"); await click("a"); await click("b"); return said();', "a 0, a 1")],
    "cleanup": [
        (HOOKS + """export default function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log("start " + n);
    return () => console.log("stop " + n);
  }, [n]);
  return <button onClick={() => setN(n + 1)}>+</button>;
}""", 'await click("+"); return said();', "start 0, stop 0, start 1"),
        (HOOKS + """function Child() {
  useEffect(() => {
    console.log("start");
    return () => console.log("stop");
  }, []);
  return <p>child</p>;
}
export default function App() {
  const [show, setShow] = useState(true);
  return <>{show && <Child />}<button onClick={() => setShow(false)}>hide</button></>;
}""", 'await click("hide"); return said();', "start, stop"),
    ],
    "snapshot": [(HOOKS + """export default function App() {
  const [n, setN] = useState(0);
  return <><p>{n}</p><button onClick={() => { setN(n + 1); console.log(n); }}>+</button></>;
}""", 'await click("+"); return said() + " | " + read("p");', "0 | 1")],
    "updater": [(HOOKS + """export default function App() {
  const [n, setN] = useState(0);
  return (
    <>
      <p>{n}</p>
      <button onClick={() => { setN(n + 1); setN(n + 1); }}>plain</button>
      <button onClick={() => { setN((c) => c + 1); setN((c) => c + 1); }}>updater</button>
    </>
  );
}""", 'await click("plain"); const a = read("p"); await click("updater"); return a + " " + read("p");', "1 3")],
    "ref": [(HOOKS + """export default function App() {
  const r = useRef(0);
  const [s, setS] = useState(0);
  console.log("draw " + r.current);
  return (
    <>
      <button onClick={() => { r.current += 1; }}>ref</button>
      <button onClick={() => setS(s + 1)}>state</button>
    </>
  );
}""", 'await click("ref"); await click("ref"); await click("state"); return said();', "draw 0, draw 2")],
    "and_zero": [("""export default function App() {
  const n = 0;
  return <div>{n && <p>has</p>}</div>;
}""", "return html();", "<div>0</div>")],
    "memo": [(HOOKS + """export default function App() {
  const [a, setA] = useState(0);
  const [b, setB] = useState(0);
  const twice = useMemo(() => { console.log("calc " + a); return a * 2; }, [a]);
  return <><p>{twice}</p><button onClick={() => setA(a + 1)}>a</button><button onClick={() => setB(b + 1)}>b</button></>;
}""", 'await click("b"); await click("a"); return said() + " | " + read("p");', "calc 0, calc 1 | 2")],
    "reducer": [(HOOKS + """function reducer(state, action) {
  console.log("reducer " + state + " " + action.type);
  return action.type === "add" ? state + 1 : state;
}
export default function App() {
  const [n, dispatch] = useReducer(reducer, 0);
  return <><p>{n}</p><button onClick={() => dispatch({ type: "add" })}>add</button></>;
}""", 'await click("add"); return said() + " | " + read("p");', "reducer 0 add | 1")],
    "call_in_handler": [("""function hello() { console.log("hello ran"); }
export default function App() {
  return <button onClick={hello()}>Bad</button>;
}""", 'const before = said(); await click("Bad"); return before + " | " + said();', "hello ran | hello ran")],
}


@functools.cache
def _ran() -> dict[str, str]:
    cases = {f"{key}#{i}": (code, probe) for key, checks in CHECKS.items() for i, (code, probe, _w) in enumerate(checks)}
    return runner.run(cases)


def rows_of(code: str) -> list[dict]:
    return X.explain_jsx(code, run=False)["lines"]


def text_of(code: str, line: int) -> str:
    return next(r["text"] for r in rows_of(code) if r["line"] == line)


class FactTests(unittest.TestCase):
    def test_every_fact_has_a_check(self):
        self.assertEqual(sorted(CHECKS), sorted(X.FACTS))

    @unittest.skipIf(runner.missing(), runner.missing() or "")
    def test_every_fact_holds_in_react(self):
        got = _ran()
        for key, checks in CHECKS.items():
            for i, (_code, _probe, want) in enumerate(checks):
                with self.subTest(fact=key, case=i):
                    self.assertEqual(got[f"{key}#{i}"], want, X.FACTS[key])


class CoverageTests(unittest.TestCase):
    def test_every_line_of_every_react_piece_gets_a_row_of_its_own(self):
        total = 0
        for module, pieces in corpus().items():
            self.assertTrue(pieces, f"no React code found in {module}")
            for code in pieces:
                rows, fallbacks = X.read_rows(code)
                total += len(rows)
                with self.subTest(module=module, first=code.splitlines()[0][:60]):
                    lines = code.splitlines()
                    self.assertEqual([lines[n - 1].strip() for n in fallbacks], [])
        self.assertGreater(total, 1500)

    def test_no_jsx_tag_is_read_as_a_comparison(self):
        for pieces in corpus().values():
            for code in pieces:
                for r in X.read_rows(code)[0]:
                    tagged = re.sub(r'"[^"]*"', "", r["source"])  # a tag inside a string is text, not JSX
                    if re.search(r"<[A-Za-z/>]", tagged):
                        self.assertNotRegex(r["text"], r"less than|greater than", r["source"])


class RowTests(unittest.TestCase):
    def test_a_call_in_onclick_runs_while_drawing(self):
        code = "export default function App() {\n  return <button onClick={hello()}>Bad</button>;\n}"
        said = text_of(code, 2)
        self.assertIn("gets what hello() returns", said)
        self.assertIn("runs while the component is drawn", said)
        self.assertNotIn("clicking it runs", said)
        arrow = text_of(code.replace("{hello()}", "{() => hello()}"), 2)
        self.assertIn("clicking it runs hello()", arrow)

    def test_an_effects_list_is_read_from_the_line_that_closes_it(self):
        def effect(deps: str) -> str:
            code = ("export default function App() {\n  useEffect(() => {\n    console.log(1);\n  }" + deps
                    + ");\n  return null;\n}")
            return text_of(code, 2)

        self.assertIn(X.FACTS["effect_every"], effect(""))
        self.assertIn(X.FACTS["effect_once"], effect(", []"))
        with_list = effect(", [a, b]")
        self.assertIn("Its list is a and b.", with_list)
        self.assertIn(X.FACTS["effect_deps"], with_list)
        self.assertIn(X.FACTS["effect_once"], text_of("function A() {\n  useEffect(() => go(), []);\n}", 2))

    def test_a_fact_is_said_once_per_explanation(self):
        code = ("export default function App() {\n  useEffect(() => a(), []);\n  useEffect(() => b(), []);\n"
                "  return null;\n}")
        said = " ".join(r["text"] for r in rows_of(code))
        self.assertEqual(said.count(X.FACTS["effect_once"]), 1)

    def test_state_setters_say_what_they_ask_for(self):
        code = ("function C() {\n  const [count, setCount] = useState(0);\n  setCount(count + 1);\n"
                "  setCount((c) => c + 1);\n}")
        self.assertIn("a piece of state, count, starting at 0", text_of(code, 2))
        self.assertIn("count set to count + 1", text_of(code, 3))
        self.assertIn(X.FACTS["snapshot"], text_of(code, 3))
        self.assertIn(X.FACTS["updater"], text_of(code, 4))

    def test_objects_nesting_and_the_zero_warning(self):
        code = """export default function App() {
  const items = [
    { id: 1, name: "Milk" },
  ];
  return (
    <ul>
      {open && <p>Hi</p>}
      {items.length && <p>{items.length} new</p>}
      <li><b>{x}</b> pts</li>
    </ul>
  );
}"""
        self.assertEqual(text_of(code, 2), "Makes items, a list written out below.")
        self.assertEqual(text_of(code, 3), 'An object: id is 1 and name is "Milk".')
        self.assertNotIn("0 itself", text_of(code, 7))
        self.assertIn(X.FACTS["and_zero"], text_of(code, 8))
        self.assertIn('a <b> with the value of x then "pts"', text_of(code, 9))
        self.assertTrue(text_of(code, 6).startswith("A <ul> element"))

    def test_multi_line_tags_and_components(self):
        code = """function Shop() {
  return (
    <Item
      name="Milk"
      onRemove={() => remove(1)}
    />
  );
}"""
        self.assertIn("Starts the component Item", text_of(code, 3))
        self.assertIn('name ("Milk")', text_of(code, 4))
        self.assertIn("onRemove", text_of(code, 5))
        self.assertIn("Defines the component Shop", text_of(code, 1))


class RobustnessTests(unittest.TestCase):
    def test_it_never_raises_and_stays_quick(self):
        pieces = [c for cs in corpus().values() for c in cs]
        lines = [l for c in pieces for l in c.splitlines()]
        rng = random.Random(20261217)
        odd = ["", "<", "<<<>>>", "{", "}", "{{{{", "<div", "<div onClick={", "useEffect(() => {", "return (",
               "<a href='x'>" * 300, "{x && " * 300, "const [a, b] = useState(", "export default", "\t\t<p>\n" * 50]
        started = time.perf_counter()
        for _ in range(300):
            code = "\n".join(rng.sample(lines, rng.randint(1, 30)))
            X.explain_jsx(code, run=False)
        for code in odd:
            X.explain_jsx(code, run=False)
        self.assertLess(time.perf_counter() - started, 30)

    def test_empty_code(self):
        self.assertFalse(X.explain_jsx("   ", run=False)["ok"])


@unittest.skipIf(runner.missing(), runner.missing() or "")
class OutputNoteTests(unittest.TestCase):
    def test_the_note_says_what_it_logged_and_what_is_on_the_page(self):
        code = 'export default function App() {\n  console.log("hi");\n  return <p>Hello</p>;\n}'
        got = X.explain_jsx(code)
        self.assertEqual(got["output_notes"], ["It printed: hi", "On the page it shows: <p>Hello</p>"])
        self.assertIsNone(got["error_note"])

    def test_a_throw_is_the_error_note(self):
        code = 'export default function App() {\n  throw new Error("no");\n}'
        got = X.explain_jsx(code)
        self.assertEqual(got["output_notes"], [])
        self.assertIn("no", got["error_note"])


if __name__ == "__main__":
    unittest.main()
