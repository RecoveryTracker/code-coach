"""The React tab's questions.

Two halves. The content rules hold everywhere: ids, choices, levels, a
real explanation. The React half runs every question in React 19 (the copy
in web/node_modules, bundled by esbuild, in headless Chrome: see
tests/react_oracle.py) and requires the probe's result to be exactly the
hand-written answer. It is skipped, naming why, where there is no Chrome or
no web/node_modules.
"""

from __future__ import annotations

import functools
import unittest

from code_coach.react import families, question, questions
from tests import react_oracle


@functools.lru_cache(maxsize=None)
def _ran() -> dict[str, str]:
    return react_oracle.run({q.id: (q.code, q.probe) for q in questions()})


class ShapeTests(unittest.TestCase):
    def test_there_are_enough_in_enough_families(self) -> None:
        self.assertGreaterEqual(len(questions()), 30)
        self.assertGreaterEqual(len(families()), 5)
        for family in families():
            self.assertGreaterEqual(len(questions(family)), 2, family)

    def test_ids_are_unique_and_findable(self) -> None:
        ids = [q.id for q in questions()]
        self.assertEqual(len(ids), len(set(ids)))
        for q in questions():
            self.assertIs(question(q.id), q)
        self.assertIsNone(question("no-such-question"))

    def test_each_question_is_well_formed(self) -> None:
        for q in questions():
            with self.subTest(q.id):
                self.assertRegex(q.id, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertIn(q.level, range(1, 6))
                self.assertLessEqual(len(q.code.split("\n")), 30)
                self.assertNotIn("\t", q.code)
                self.assertIn("export default", q.code)
                self.assertTrue(q.question.endswith("?"), q.question)
                self.assertEqual(len(q.decoys), 3)
                self.assertNotIn(q.answer, q.decoys)
                self.assertEqual(len(set(q.decoys)), 3)
                self.assertEqual(len(q.choices), 4)
                self.assertEqual(q.answer, q.answer.strip())
                self.assertGreater(len(q.why), 60)

    def test_choices_do_not_give_the_answer_away_by_position(self) -> None:
        firsts = sum(1 for q in questions() if q.choices[0] == q.answer)
        self.assertLess(firsts, len(questions()) * 0.6)


@unittest.skipIf(react_oracle.missing(), react_oracle.missing() or "")
class ReactTests(unittest.TestCase):
    def test_the_answer_is_what_react_does(self) -> None:
        got = _ran()
        for q in questions():
            with self.subTest(q.id):
                self.assertEqual(got[q.id], q.answer, f"{q.id}: React gave {got[q.id]!r}")

    def test_no_decoy_is_also_what_react_does(self) -> None:
        got = _ran()
        for q in questions():
            with self.subTest(q.id):
                self.assertNotIn(got[q.id], q.decoys)

    def test_the_oracle_reports_a_snippet_that_does_not_build(self) -> None:
        got = react_oracle.run({
            "good": ("export default function App() { return <p>ok</p>; }", ""),
            "bad": ("export default function App() { return <p>{oops(</p>; }", ""),
        })
        self.assertEqual(got["good"], "<p>ok</p>")
        self.assertTrue(got["bad"].startswith("ERROR: does not build"), got["bad"])


class RouteTests(unittest.TestCase):
    """The routes, called directly the way the other route tests do."""

    def test_explain_reads_jsx_and_still_gives_the_words(self) -> None:
        from code_coach.api import server
        from code_coach.api.schemas import ExplainRequest

        react = server.explain(ExplainRequest(
            code='export default function App() {\n  const n = 0;\n  return <p>{n && "new"}</p>;\n}',
            language="javascript")).model_dump()
        self.assertTrue(react["ok"])
        self.assertIn("defines the component App", react["summary"])
        self.assertEqual([r["line"] for r in react["lines"]], [1, 2, 3])
        self.assertNotRegex(" ".join(r["text"] for r in react["lines"]), "less than|greater than")
        self.assertIn("On the page it shows: <p>0</p>", react["output_notes"])
        self.assertIn("Falsy", [w["term"] for w in react["words"]])
        plain = server.explain(ExplainRequest(code="const n = 0;\nconsole.log(n < 1);", language="javascript"))
        self.assertTrue(plain.ok)

    def _check(self, question_id: str, answer: str):
        from code_coach.api import server
        from code_coach.api.schemas import FlutterCheckRequest

        return server.react_check(FlutterCheckRequest(question_id=question_id, answer=answer))

    def test_the_list_never_carries_the_answer(self) -> None:
        from code_coach.api import server

        data = server.react_list()
        names = [f["name"] for f in data["families"]]
        self.assertEqual(names, list(families()))
        for family in data["families"]:
            for item in family["questions"]:
                self.assertNotIn("answer", item)
                self.assertNotIn("why", item)
                self.assertEqual(len(item["choices"]), 4)

    def test_checking_records_a_right_answer_only(self) -> None:
        from code_coach.api import server

        q = questions()[0]
        before = next(i for f in server.react_list()["families"] for i in f["questions"] if i["id"] == q.id)
        bad = self._check(q.id, q.decoys[0])
        self.assertFalse(bad.passed)
        self.assertEqual(bad.expect, q.answer)
        self.assertEqual(bad.done, 0)
        good = self._check(q.id, q.answer)
        self.assertTrue(good.passed)
        self.assertEqual(good.done, before["done"] + 1)
        after = next(i for f in server.react_list()["families"] for i in f["questions"] if i["id"] == q.id)
        self.assertEqual(after["done"], good.done)

    def test_a_right_answer_keeps_the_quest_history_working(self) -> None:
        """React is a session source, so a React question answered right shows up in Quests' History, which must
        know the kind's tab and name."""
        from code_coach import quests
        from code_coach.api import server

        q = questions()[0]
        self._check(q.id, q.answer)
        self.assertEqual(quests.MODES.get("react"), "react")
        self.assertEqual(quests.KIND_NAMES.get("react"), "React")
        quests.history(server._store.load())

    def test_an_unknown_question_is_404(self) -> None:
        from fastapi import HTTPException

        with self.assertRaises(HTTPException) as caught:
            self._check("nope", "x")
        self.assertEqual(caught.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
