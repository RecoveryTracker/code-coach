"""Pages 268-277: JavaScript, React.

The expected outputs come from emit_jsreact, worked out in Python by React's rules; the reference programs are then
held to React 19 itself (tests/react_oracle.py: esbuild + web/node_modules, headless Chrome), all in one batch.
One exercise also goes through the Workbook's own Check route, which runs React through engine.run_code.
"""

from __future__ import annotations

import functools
import unittest

from code_coach.workbook import content_jsreact, emit_jsreact, page, pages
from code_coach.workbook.content_jsreact import JSREACT_PAGES
from tests import react_oracle

EXERCISES = [e for p in JSREACT_PAGES for e in p.exercises]


@functools.lru_cache(maxsize=None)
def _ran() -> dict[str, str]:
    return react_oracle.run({
        e.id: (emit_jsreact.solution("javascript", e.shape, e.args), react_oracle.PROGRAM_PROBE)
        for e in EXERCISES
    })


class ShapeTests(unittest.TestCase):
    def test_ten_pages_numbered_268_to_277_in_order(self) -> None:
        self.assertEqual([p.number for p in JSREACT_PAGES], list(range(268, 278)))
        self.assertEqual([p.exercises[0].shape for p in JSREACT_PAGES], list(emit_jsreact.SHAPE_IDS))

    def test_no_other_page_uses_these_numbers(self) -> None:
        mine = {p.id for p in JSREACT_PAGES}
        for p in pages("javascript"):
            if p.id not in mine:
                self.assertNotIn(p.number, range(268, 278), p.id)

    def test_every_page_is_offered_in_javascript_only(self) -> None:
        offered = {p.id for p in pages("javascript")}
        for p in JSREACT_PAGES:
            self.assertIn(p.id, offered)
            self.assertEqual(p.languages, ("javascript",))
            self.assertIs(page(p.id), p)
            self.assertGreaterEqual(len(p.exercises), 10)

    def test_every_exercise_has_an_answer_and_a_cost(self) -> None:
        for e in EXERCISES:
            with self.subTest(e.id):
                code = e.answer("javascript")
                self.assertIsNotNone(code)
                self.assertTrue(react_oracle.is_react(code))
                self.assertIsNone(e.answer("python"))
                self.assertTrue(e.expect.strip())
                self.assertIsNotNone(emit_jsreact.for_shape(e.shape))
                self.assertTrue(e.prompt.strip())

    def test_ids_are_unique(self) -> None:
        ids = [e.id for e in EXERCISES]
        self.assertEqual(len(ids), len(set(ids)))
        _ = content_jsreact


@unittest.skipIf(react_oracle.missing(), react_oracle.missing() or "")
class ReactTests(unittest.TestCase):
    def test_every_reference_program_renders_what_it_should(self) -> None:
        got = _ran()
        for e in EXERCISES:
            with self.subTest(e.id):
                self.assertEqual(got[e.id], e.expect)

    def test_the_check_route_runs_react(self) -> None:
        from code_coach.api import server
        from code_coach.api.schemas import WorkbookCheckRequest

        e = JSREACT_PAGES[0].exercises[0]
        right = server.workbook_check(WorkbookCheckRequest(
            page_id=JSREACT_PAGES[0].id, exercise_id=e.id, code=e.answer("javascript"),
            language="javascript", review=True))
        self.assertTrue(right.passed, right.stderr)
        wrong = server.workbook_check(WorkbookCheckRequest(
            page_id=JSREACT_PAGES[0].id, exercise_id=e.id,
            code="export default function App() {\n  return <p>nope</p>;\n}",
            language="javascript", review=True))
        self.assertFalse(wrong.passed)
        self.assertEqual(wrong.stdout.strip(), "<p>nope</p>")
        broken = server.workbook_check(WorkbookCheckRequest(
            page_id=JSREACT_PAGES[0].id, exercise_id=e.id,
            code="export default function App() {\n  return <p>{oops(</p>;\n}",
            language="javascript", review=True))
        self.assertFalse(broken.passed)
        self.assertTrue(broken.failed_to_run)
        self.assertIn("line 2", broken.stderr)


if __name__ == "__main__":
    unittest.main()
