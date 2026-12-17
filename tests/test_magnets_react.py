"""The React magnets: the same rules as tests/test_magnets.py.

The load-bearing test is `test_every_puzzle_prints_what_it_claims`: a magnet is
marked by running what was arranged, so the typed-out expected output is the
whole marker, and here it is held to what React 19 renders in a real browser
(code_coach/react/runner.py), all in ONE batch. That some arrangement is refused, and the
shape rules every magnet shares, are tests/test_magnets.py's (it runs React magnets too).
"""

from __future__ import annotations

import functools
import unittest

from code_coach.magnets import magnet_families, magnets, same_pieces
from code_coach.magnets.content_react import FAMILY, REACT_MAGNETS
from code_coach.react.runner import PROGRAM_PROBE, missing, run

SEEDS = range(6)  # the shuffles the shape test looks at


@functools.lru_cache(maxsize=None)
def _batch() -> dict[str, str]:
    cases = {}
    for m in REACT_MAGNETS:
        cases[m.id] = ("\n".join(m.pieces), PROGRAM_PROBE)
    return run(cases)


class ShapeTests(unittest.TestCase):
    def test_ids_are_unique_and_the_family_is_react(self) -> None:
        ids = [m.id for m in REACT_MAGNETS]
        self.assertEqual(len(ids), len(set(ids)))
        for m in REACT_MAGNETS:
            self.assertTrue(m.id.startswith("magnet-react-"), m.id)
            self.assertEqual((m.family, m.language), (FAMILY, "javascript"))

    def test_every_one_is_a_react_module_with_something_to_arrange(self) -> None:
        for m in REACT_MAGNETS:
            with self.subTest(magnet=m.id):
                self.assertIn("export default", m.code)
                self.assertGreaterEqual(len(m.pieces), 6)
                self.assertTrue(all(p.strip() for p in m.pieces))
                self.assertGreater(len(m.note), 80)

    def test_the_stages_cover_every_line_in_order(self) -> None:
        for m in REACT_MAGNETS:
            with self.subTest(magnet=m.id):
                self.assertTrue(m.plan)
                self.assertEqual(sum(n for _, n in m.plan), len(m.pieces))
                self.assertTrue(all(n > 0 for _, n in m.plan))
                labels = [label for label, _ in m.plan]
                self.assertEqual(len(labels), len(set(labels)))
                for label in labels:
                    self.assertNotIn(label.strip(), m.pieces, "a label is a description, not a line")

    def test_levels_rise(self) -> None:
        levels = [m.level for m in REACT_MAGNETS]
        self.assertEqual(levels, sorted(levels))

    def test_the_shuffle_hands_back_the_same_pieces_in_another_order(self) -> None:
        for m in REACT_MAGNETS:
            for s in SEEDS:
                got = list(m.shuffled(seed=s))
                self.assertTrue(same_pieces(m, got))
                self.assertNotEqual(got, list(m.pieces))


@unittest.skipIf(missing(), missing() or "")
class OutputTests(unittest.TestCase):
    def test_every_puzzle_prints_what_it_claims(self) -> None:
        got = _batch()
        for m in REACT_MAGNETS:
            with self.subTest(magnet=m.id):
                self.assertEqual(got[m.id], m.expect)

    def test_a_const_used_above_its_line_is_an_error(self) -> None:
        m = next(x for x in REACT_MAGNETS if x.id == "magnet-react-filter")
        lines = list(m.pieces)
        left = "  const left = tasks.filter((t) => !t.done);"
        lines.remove(left)
        lines.insert(lines.index("}"), left)
        got = run({"x": ("\n".join(lines), PROGRAM_PROBE)})["x"]
        self.assertTrue(got.startswith("ERROR: ReferenceError"), got)


@unittest.skipIf(missing(), missing() or "")
class RouteTests(unittest.TestCase):
    def _check(self, magnet_id: str, lines: list[str]):
        from code_coach.api import server
        from code_coach.api.schemas import MagnetCheckRequest

        return server.magnet_check(MagnetCheckRequest(magnet_id=magnet_id, lines=lines))

    def test_the_family_is_served(self) -> None:
        from code_coach.api import server

        self.assertIn(FAMILY, magnet_families())
        self.assertEqual([m.id for m in magnets(FAMILY)], [m.id for m in REACT_MAGNETS])
        family = next(f for f in server.magnet_list()["families"] if f["name"] == FAMILY)
        self.assertEqual({row["language"] for row in family["magnets"]}, {"javascript"})

    def test_the_intended_order_passes_and_a_broken_one_names_the_line(self) -> None:
        m = REACT_MAGNETS[0]
        got = self._check(m.id, list(m.pieces))
        self.assertTrue(got.passed, got.broke or got.printed)
        f = next(x for x in REACT_MAGNETS if x.id == "magnet-react-filter")
        lines = list(f.pieces)
        left = "  const left = tasks.filter((t) => !t.done);"
        lines.remove(left)
        lines.insert(lines.index("}"), left)
        bad = self._check(f.id, lines)
        self.assertFalse(bad.passed)
        self.assertIn("ReferenceError", bad.broke)


if __name__ == "__main__":
    unittest.main()
