"""The React hunts: a component called with props, judged on the HTML it renders.

tests/test_bughunt.py holds every hunt (these included) to the general rules: the
fixed program passes every case, the broken one fails some and passes some, the
report reproduces, the fix changes one or two lines. This file checks what is
React's own: the driver that mounts a component per case (code_coach/react/
runner.py `run_hunt`), props that must not be changed, and how the hunt is shown.
"""

from __future__ import annotations

import unittest

from code_coach.bughunt import REACT_FAMILY, hunt, hunt_families, hunts, is_react, run_cases, try_input
from code_coach.bughunt.content_react import REACT_HUNTS
from code_coach.react.runner import missing


class ShapeTests(unittest.TestCase):
    def test_they_are_javascript_hunts_in_the_react_family(self) -> None:
        for h in REACT_HUNTS:
            with self.subTest(hunt=h.id):
                self.assertTrue(h.id.startswith("hunt-react-"))
                self.assertEqual((h.language, h.family), ("javascript", REACT_FAMILY))
                self.assertTrue(is_react(h))
                self.assertTrue(h.name[0].isupper(), "a component's name starts with a capital")
                self.assertIn(f"function {h.name}(", h.start)
                self.assertNotIn("export default", h.start, "the driver adds the module's default export")

    def test_the_signature_is_the_component_with_its_props(self) -> None:
        h = hunt("hunt-react-default-null")
        self.assertEqual(h.signature, "<Profile name={name} size={size} />")

    def test_every_oracle_answer_is_html(self) -> None:
        for h in REACT_HUNTS:
            for args in h.cases:
                self.assertTrue(h.answer(args).startswith("<"), (h.id, args))


@unittest.skipIf(missing(), missing() or "")
class DriverTests(unittest.TestCase):
    def test_the_family_is_registered(self) -> None:
        self.assertIn(REACT_FAMILY, hunt_families())
        self.assertEqual({h.id for h in hunts(REACT_FAMILY)}, {h.id for h in REACT_HUNTS})

    def test_changing_a_prop_fails_the_case_even_when_the_page_is_right(self) -> None:
        h = hunt("hunt-react-sort-props")
        # Sorted best-first already, so the page is the same, but sort still wrote to the prop.
        sneaky = h.fixed.replace("[...scores].sort", "scores.sort").replace(
            "export function Scores({ scores }) {", "export function Scores({ scores }) {\n  scores.reverse(); scores.reverse();")
        outcome = run_cases(h, sneaky, (([9, 5, 1],), ([1, 2],)))
        self.assertFalse(outcome.results[1].passed)
        self.assertTrue(outcome.results[1].changed)

    def test_a_missing_component_is_named(self) -> None:
        h = hunt("hunt-react-zero-count")
        outcome = run_cases(h, h.fixed.replace("function Cart(", "function Basket("))
        self.assertIn("there is no function called Cart", outcome.broke)

    def test_a_syntax_error_names_the_line(self) -> None:
        h = hunt("hunt-react-zero-count")
        outcome = run_cases(h, h.fixed.replace("<b>{count} items</b>", "<b>{count} items</i>"))
        self.assertTrue(outcome.broke)
        self.assertIn("App.jsx:2", outcome.broke)

    def test_a_crash_in_one_case_is_that_case_only(self) -> None:
        h = hunt("hunt-react-stale-updates")
        throws = h.fixed.replace("  const [n, setN] = useState(start);\n",
                                 "  const [n, setN] = useState(start);\n"
                                 "  if (steps > 3) throw new RangeError(\"too many steps\");\n")
        self.assertNotEqual(throws, h.fixed)
        outcome = run_cases(h, throws, ((5, 1), (2, 4)))
        self.assertTrue(outcome.results[0].passed)
        self.assertEqual(outcome.results[1].error, "RangeError: too many steps")

    def test_trying_the_report_says_what_it_rendered(self) -> None:
        h = hunt("hunt-react-zero-count")
        got = try_input(h, h.reported)
        self.assertTrue(got.reproduced)
        self.assertEqual((got.got, got.want), ("<p>Cart0</p>", "<p>Cart</p>"))


if __name__ == "__main__":
    unittest.main()
