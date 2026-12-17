"""Predict the output, in React: every written answer held to React 19 (tests/react_oracle.py), in one batch."""

from __future__ import annotations

import functools
import unittest

from code_coach.api import server
from code_coach.api.schemas import PredictCheckRequest
from code_coach.kata.predict import PUZZLES, language_of
from code_coach.kata.predict_react import REACT, REACT_PUZZLES
from tests import react_oracle


@functools.lru_cache(maxsize=None)
def _ran() -> dict[str, str]:
    return react_oracle.run({p.id: (p.code, react_oracle.PROGRAM_PROBE) for p in REACT_PUZZLES})


class ShapeTests(unittest.TestCase):
    def test_the_set_is_registered_as_one_javascript_family(self) -> None:
        ids = {p.id for p in PUZZLES}
        for p in REACT_PUZZLES:
            self.assertIn(p.id, ids)
            self.assertEqual(p.family, REACT)
            self.assertTrue(p.id.startswith("predict-react-"))
            self.assertTrue(react_oracle.is_react(p.code))
        self.assertEqual(language_of(REACT), "javascript")
        self.assertGreaterEqual(len(REACT_PUZZLES), 12)
        self.assertEqual(len({p.id for p in REACT_PUZZLES}), len(REACT_PUZZLES))

    def test_levels_and_reasons(self) -> None:
        for p in REACT_PUZZLES:
            with self.subTest(p.id):
                self.assertIn(p.level, range(1, 6))
                self.assertGreater(len(p.why), 80)
                self.assertEqual(p.expect, p.expect.strip())
        self.assertEqual({p.level for p in REACT_PUZZLES}, {1, 2, 3, 4, 5})


@unittest.skipIf(react_oracle.missing(), react_oracle.missing() or "")
class ReactTests(unittest.TestCase):
    def test_react_agrees_with_every_written_answer(self) -> None:
        got = _ran()
        for p in REACT_PUZZLES:
            with self.subTest(p.id):
                self.assertEqual(got[p.id], p.expect)

    def test_the_check_route_marks_a_typed_guess(self) -> None:
        p = REACT_PUZZLES[1]
        self.assertTrue(server.predict_check(PredictCheckRequest(puzzle_id=p.id, guess=p.expect + "\n")).passed)
        self.assertFalse(server.predict_check(PredictCheckRequest(puzzle_id=p.id, guess="render 0")).passed)


if __name__ == "__main__":
    unittest.main()
