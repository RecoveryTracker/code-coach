"""The Canvas React track: App.jsx, bundled with React by the server, checked in a real browser.

Every solution passes its check, every starter fails it, the usual mistakes fail it and other correct ways pass -
all in ONE headless Chrome (canvas/dom.py `check_pages`). The bundling (code_coach/react/canvas.py) is held to
naming App.jsx's own lines, and the page the preview loads is the one the check loads.
"""

from __future__ import annotations

import unittest

from code_coach.canvas import STEPS as ALL_STEPS
from code_coach.canvas import check_step, step
from code_coach.canvas.content_react import REACT_STEPS, TRACK
from code_coach.canvas.dom import check_pages, page, source_html
from code_coach.react.runner import missing


def _swap(code: str, old: str, new: str) -> str:
    assert code.count(old) == 1, old
    return code.replace(old, new)


def _s(step_id: str):
    return next(s for s in REACT_STEPS if s.id == step_id)


#: Wrong ways to do a step, each of which must fail its check: (step id, what is wrong, the code).
MISTAKES = (
    ("react-01-jsx", "two elements side by side, no wrapper",
     lambda s: _swap(_swap(s.solution, '    <main className="app">\n', ""), "    </main>\n", "")),
    ("react-04-state", "a plain variable instead of state",
     lambda s: _swap(_swap(s.solution, "const [open, setOpen] = useState(true);", "let open = true;"),
                     "onClick={() => setOpen(!open)}", "onClick={() => { open = !open; }}")),
    ("react-05-input", "value with no onChange",
     lambda s: _swap(s.solution, ' onChange={(e) => setText(e.target.value)}', "")),
    ("react-06-add", "the submit is not stopped, so the page would reload",
     lambda s: _swap(s.solution, "    e.preventDefault();\n", "")),
    ("react-06-add", "the box is not emptied",
     lambda s: _swap(s.solution, '    setText("");\n', "")),
    ("react-07-update", "change the object in place and set the same array",
     lambda s: _swap(s.solution, "setItems(items.map((it) => (it.id === id ? { ...it, qty: it.qty + 1 } : it)));",
                     "items.find((it) => it.id === id).qty += 1; setItems(items);")),
    ("react-08-remove", "splice, then set the same array",
     lambda s: _swap(s.solution, "setItems(items.filter((it) => it.id !== id));",
                     "items.splice(items.findIndex((it) => it.id === id), 1); setItems(items);")),
    ("react-09-derived", "a total kept in state that only the + updates",
     lambda s: _swap(s.solution, "  const total = items.reduce((sum, it) => sum + it.qty, 0);\n",
                     "  const [total] = useState(15);\n")),
    ("react-10-storage", "loads but never saves",
     lambda s: _swap(s.solution, '    localStorage.setItem("shopping", JSON.stringify(items));\n', "")),
    ("react-10-storage", "saves but always starts from START",
     lambda s: _swap(s.solution, 'useState(() => JSON.parse(localStorage.getItem("shopping")) ?? START)',
                     "useState(START)")),
    ("react-11-undo", "undo puts the item back at the end",
     lambda s: _swap(s.solution, "setItems([...items.slice(0, last.index), last.item, ...items.slice(last.index)]);",
                     "setItems([...items, last.item]);")),
    ("react-11-undo", "last is never cleared",
     lambda s: _swap(s.solution, "    setLast(null);\n", "")),
    ("react-12-sort", "sort the state itself",
     lambda s: _swap(s.solution, "[...items].sort(", "items.sort(")),
)

#: Other correct ways, each of which must pass: (step id, what is different, the code).
OTHER_WAYS = (
    ("react-04-state", "an updater function and a ternary",
     lambda s: _swap(s.solution, "onClick={() => setOpen(!open)}", "onClick={() => setOpen((o) => !o)}")),
    ("react-06-add", "an updater function",
     lambda s: _swap(s.solution, "setItems([...items, { id, name: text.trim(), qty: 1 }]);",
                     "setItems((prev) => [...prev, { id, name: text.trim(), qty: 1 }]);")),
    ("react-09-derived", "useMemo for the total",
     lambda s: _swap(_swap(s.solution, 'import { useState } from "react";', 'import { useMemo, useState } from "react";'),
                     "  const total = items.reduce((sum, it) => sum + it.qty, 0);\n",
                     "  const total = useMemo(() => items.reduce((sum, it) => sum + it.qty, 0), [items]);\n")),
    ("react-10-storage", "an effect with no dependency list (saves after every draw)",
     lambda s: _swap(s.solution, "  }, [items]);\n", "  });\n")),
    ("react-12-sort", "toSorted",
     lambda s: _swap(s.solution, "[...items].sort(", "items.toSorted(")),
)


class ShapeTests(unittest.TestCase):
    def test_the_track_is_registered_in_order(self) -> None:
        ids = [s.id for s in ALL_STEPS if s.track == TRACK]
        self.assertEqual(ids, [s.id for s in REACT_STEPS])
        self.assertEqual(len(ids), 12)
        for s in REACT_STEPS:
            self.assertIs(step(s.id), s)

    def test_every_step_is_a_react_page_step(self) -> None:
        for s in REACT_STEPS:
            with self.subTest(step=s.id):
                self.assertEqual((s.kind, s.surface, s.language), ("dom", "react", "javascript"))
                self.assertIn('id="root"', s.html)
                self.assertIn("export default function App()", s.solution)
                for text in (s.title, s.teaches, s.goal, s.hint):
                    self.assertTrue(text.strip())

    def test_each_starter_is_the_step_before_finished(self) -> None:
        for before, after in zip(REACT_STEPS, REACT_STEPS[1:]):
            self.assertEqual(after.starter, before.solution, after.id)

    def test_the_source_page_loads_main_jsx(self) -> None:
        self.assertIn('<script type="module" src="main.jsx"></script>', source_html(REACT_STEPS[0]))

    def test_the_node_checker_refuses_a_page_step(self) -> None:
        self.assertIsNone(check_step("no-such-step", ""))


@unittest.skipIf(missing(), missing() or "")
class BrowserTests(unittest.TestCase):
    _results: dict | None = None

    @classmethod
    def results(cls) -> dict:
        if cls._results is None:
            cases = {}
            for s in REACT_STEPS:
                cases[f"solution:{s.id}"] = (s, s.solution)
                cases[f"starter:{s.id}"] = (s, s.starter)
            for n, (sid, _, make) in enumerate(MISTAKES):
                cases[f"mistake:{n}"] = (_s(sid), make(_s(sid)))
            for n, (sid, _, make) in enumerate(OTHER_WAYS):
                cases[f"other:{n}"] = (_s(sid), make(_s(sid)))
            broken = REACT_STEPS[3].solution.replace("{open && (", "{open.nope.x && (")
            cases["throws"] = (REACT_STEPS[3], broken)
            cases["typo"] = (REACT_STEPS[0], REACT_STEPS[0].solution.replace("</h1>", "</h2>"))
            cls._results = check_pages(cases)
        return cls._results

    def test_every_solution_passes(self) -> None:
        for s in REACT_STEPS:
            with self.subTest(step=s.id):
                got = self.results()[f"solution:{s.id}"]
                self.assertTrue(got["passed"], got["message"])

    def test_every_starter_fails_with_a_message(self) -> None:
        for s in REACT_STEPS:
            with self.subTest(step=s.id):
                got = self.results()[f"starter:{s.id}"]
                self.assertFalse(got["passed"])
                self.assertTrue(got["message"])

    def test_the_usual_mistakes_fail(self) -> None:
        for n, (sid, what, _) in enumerate(MISTAKES):
            with self.subTest(step=sid, mistake=what):
                self.assertFalse(self.results()[f"mistake:{n}"]["passed"])

    def test_other_correct_ways_pass(self) -> None:
        for n, (sid, what, _) in enumerate(OTHER_WAYS):
            with self.subTest(step=sid, way=what):
                got = self.results()[f"other:{n}"]
                self.assertTrue(got["passed"], got["message"])

    def test_an_error_names_the_line_of_app_jsx(self) -> None:
        code = REACT_STEPS[3].solution
        line = code.split("\n").index("      {open && (") + 1
        got = self.results()["throws"]
        self.assertFalse(got["passed"])
        self.assertIn(f"on line {line}", got["message"])
        self.assertIn("TypeError", got["message"])

    def test_a_build_error_is_a_mistake_with_its_line(self) -> None:
        got = self.results()["typo"]
        self.assertFalse(got["passed"])
        self.assertIn("Your code has a mistake on line 4", got["message"])

    def test_the_preview_and_the_check_load_the_same_bundle(self) -> None:
        s = REACT_STEPS[0]
        play, check = page(s, s.solution, mode="play"), page(s, s.solution, mode="check")
        self.assertIn("__ccAct", play)  # the bundle is the same; only a check sets __ccMode to "check"
        self.assertEqual(play.count("createRoot"), check.count("createRoot"))


if __name__ == "__main__":
    unittest.main()
