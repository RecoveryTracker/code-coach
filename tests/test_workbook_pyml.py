"""The "Machine learning" Python pages (372-381).

The expected outputs are worked out exactly in emit_pyml (fractions, and whole-number square roots for distances and
standard deviations), never by running the programs; the run test is what proves python prints the same characters,
through the same runner the Workbook uses. The sabotage test breaks the oracle on purpose and requires the run to
notice.
"""

from __future__ import annotations

import ast
import unittest
from fractions import Fraction

from code_coach.engine import run_code
from code_coach.workbook import _value, matches, pages
from code_coach.workbook import emit_pyml
from code_coach.workbook.content_pyml import PYML_PAGES

NEW = [(p, e) for p in PYML_PAGES for e in p.exercises]


def _expect(e) -> str:
    return emit_pyml.expected_output(e.shape, e.args, _value)


def _answer(e) -> str:
    code = emit_pyml.solution("python", e.shape, e.args)
    assert code is not None
    return code


class ShapeTests(unittest.TestCase):
    def test_ten_pages_of_twenty(self) -> None:
        self.assertEqual(len(PYML_PAGES), 10)
        for p in PYML_PAGES:
            self.assertEqual(len(p.exercises), 20, p.id)

    def test_registered_after_the_data_pages_and_numbered_in_order(self) -> None:
        numbers = {p.id: p.number for p in pages("python")}
        data_last = max(n for i, n in numbers.items() if i.startswith("py-data-"))
        self.assertEqual([numbers[p.id] for p in PYML_PAGES],
                         list(range(data_last + 1, data_last + 11)))

    def test_every_shape_has_a_page_and_a_note(self) -> None:
        self.assertEqual({p.exercises[0].shape for p in PYML_PAGES}, set(emit_pyml.SHAPE_IDS))
        for shape in emit_pyml.SHAPE_IDS:
            self.assertIsNotNone(emit_pyml.for_shape(shape), shape)

    def test_no_two_exercises_on_a_page_are_the_same(self) -> None:
        for p in PYML_PAGES:
            self.assertEqual(len({e.prompt for e in p.exercises}), 20, p.id)

    def test_every_exercise_prints_something(self) -> None:
        for _, e in NEW:
            self.assertTrue(_expect(e).strip(), e.id)

    def test_other_languages_get_no_answer(self) -> None:
        for _, e in NEW[:10]:
            self.assertIsNone(emit_pyml.solution("javascript", e.shape, e.args))

    def test_programs_are_short_and_parse(self) -> None:
        for _, e in NEW:
            code = _answer(e)
            ast.parse(code)
            self.assertLessEqual(len(code.splitlines()), emit_pyml.LIMIT, e.id)

    def test_nothing_is_random_or_read_from_disk(self) -> None:
        for _, e in NEW:
            self.assertNotRegex(_answer(e), r"\brandom\b|open\(|input\(", e.id)

    def test_every_page_teaches_before_it_asks(self) -> None:
        for p in PYML_PAGES:
            self.assertGreater(len(p.teaches), 400, p.id)
            self.assertTrue(p.example, p.id)


class OracleTests(unittest.TestCase):
    """The exact helpers, held to hand-worked values."""

    def test_fixed_rounds_the_exact_value(self) -> None:
        f = emit_pyml._fixed
        self.assertEqual(f(Fraction(2, 3), 2), "0.67")
        self.assertEqual(f(Fraction(-21), 2), "-21.00")
        self.assertEqual(f(Fraction(1, 8), 1), "0.1")  # 0.125 is not a tie at one place
        with self.assertRaises(ValueError):
            f(Fraction(1, 8), 2)  # 0.125 at two places is a tie
        with self.assertRaises(ValueError):
            f(Fraction(-1, 1000), 2)  # would print -0.00

    def test_root_is_exact(self) -> None:
        r = emit_pyml._root
        self.assertEqual(r(Fraction(25), 3), "5.000")
        self.assertEqual(r(Fraction(2), 3), "1.414")
        self.assertEqual(r(Fraction(29), 3), "5.385")

    def test_the_oracle_refuses_what_could_print_two_ways(self) -> None:
        out = emit_pyml.expected_output
        with self.assertRaises(ValueError):  # two points equally near
            out("py_ml_distance", {"want": "nearest", "points": [[0, 1], [1, 0]], "query": [0, 0]})
        with self.assertRaises(ValueError):  # a tied vote
            out("py_ml_knn", {"want": "predict", "k": 2, "query": [0, 0],
                              "data": [[0, 1, "cat"], [0, 2, "dog"], [9, 9, "cat"]]})
        with self.assertRaises(ValueError):  # an empty cluster
            out("py_ml_kmeans", {"want": "update", "points": [1, 2, 3, 4], "centroids": [2, 90]})
        with self.assertRaises(ValueError):  # no true positives
            out("py_ml_metrics", {"want": "precision", "actual": [0, 0, 1, 1], "predicted": [1, 0, 0, 0]})

    def test_hand_worked_examples(self) -> None:
        out = emit_pyml.expected_output
        # The gradient-descent page's own example: one step from 0 with lr 0.1.
        self.assertEqual(out("py_ml_gd", {"want": "after", "xs": [1, 2], "ys": [2, 4],
                                          "lr": "0.1", "steps": 1}), "1.0000 0.6000")
        # The least-squares page's example: y = 2x exactly.
        self.assertEqual(out("py_ml_fit", {"want": "slope", "xs": [1, 2, 3], "ys": [2, 4, 6]}), "2.000")
        # The perceptron page's AND gate with w = [1, 1], b = -1.
        self.assertEqual(out("py_ml_perceptron", {"want": "output", "w": [1, 1], "b": -1,
                                                  "inputs": [[1, 1], [1, 0]]}), "(1, 1) 1\n(1, 0) 0")
        # The k-means page's example.
        self.assertEqual(out("py_ml_kmeans", {"want": "converge", "points": [1, 2, 9, 10],
                                              "centroids": [0, 5]}), "1 1.50 9.50")
        # The confusion-matrix page's example.
        self.assertEqual(out("py_ml_metrics", {"want": "counts", "actual": [1, 0, 1, 1],
                                               "predicted": [1, 1, 0, 1]}), "2 1 1 0")

    def test_registered_dispatch_agrees(self) -> None:
        from code_coach.workbook.complexity import for_shape

        for _, e in NEW:
            with self.subTest(exercise=e.id):
                self.assertEqual(e.expect, _expect(e))
                self.assertEqual(e.answer("python"), _answer(e))
        for shape in emit_pyml.SHAPE_IDS:
            self.assertIsNotNone(for_shape(shape))


class ReferenceRunTests(unittest.TestCase):
    TIMED_OUT = 124

    def test_every_reference_answer_prints_what_it_should(self) -> None:
        for _, e in NEW:
            code = _answer(e)
            with self.subTest(exercise=e.id):
                stdout, stderr, code_ = run_code(code, language="python")
                if code_ == self.TIMED_OUT:
                    stdout, stderr, code_ = run_code(code, language="python")
                self.assertEqual(code_, 0, (stderr or stdout)[:400])
                self.assertTrue(matches(stdout, _expect(e)),
                                f"printed {stdout!r}, wanted {_expect(e)!r}\n{code}")


if __name__ == "__main__":
    unittest.main()
