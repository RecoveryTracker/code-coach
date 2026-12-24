"""Fill the gap: which pieces are taken out of a Workbook answer, the check, the hints and the saved steps.

The answers themselves are the Workbook's, and tests/test_workbook.py runs those; here every round of every language is
held to being a real program with sensible gaps, and rounds are played for real in the quick languages.
"""

from __future__ import annotations

import unittest
from concurrent.futures import ThreadPoolExecutor

from fastapi import HTTPException

from code_coach import fillgap
from code_coach.api import server
from code_coach.api.schemas import FillGapRequest
from code_coach.engine import run_code
from code_coach.fillgap import store
from code_coach.languages import LANGUAGES
from code_coach.workbook import has_workbook, pages

WITH_BOOK = [lang.id for lang in LANGUAGES if has_workbook(lang.id)]
STEPS = range(len(fillgap.STEPS))
QUICK = ("python", "javascript", "sql", "bash", "ruby", "lua", "php")


def missing(language: str, page_id: str, step: int, turn: int = 0) -> list[str]:
    return [g.text for g in store.find(language, page_id, step, turn).gaps]


class RoundTests(unittest.TestCase):
    def test_nearly_every_page_that_teaches_something_is_here_in_every_language(self) -> None:
        for language in WITH_BOOK:
            taught = [p.id for p in pages(language) if p.tier in fillgap.TIERS]
            here = [p.id for p in fillgap.rounds(language)]
            with self.subTest(language=language):
                self.assertEqual(here, [i for i in taught if i in set(here)])
                self.assertGreaterEqual(len(here), 0.9 * len(taught))

    def test_every_round_is_the_workbooks_program_with_pieces_out(self) -> None:
        for language in WITH_BOOK:
            for page in fillgap.rounds(language):
                rounds = [store.find(language, page.id, s, 0) for s in STEPS]
                with self.subTest(language=language, page=page.id):
                    self.assertEqual(len({r.exercise.id for r in rounds}), 3)
                    sizes = [len(r.gaps) for r in rounds]
                    self.assertEqual(sizes[0], 1)
                    self.assertGreaterEqual(sizes[1], 2)
                    self.assertGreaterEqual(sizes[2], 3)
                    self.assertLessEqual(sizes[2], fillgap.MOST)
                    for r in rounds:
                        sent = r.payload()
                        self.assertEqual(fillgap.fill(sent["around"], [g.text for g in r.gaps]),
                                         r.exercise.answer(language))
                        for g in r.gaps:
                            self.assertEqual(g.text, g.text.strip())
                            self.assertNotRegex(g.text, r"\n|^$")
                            self.assertLessEqual(len(g.text), store.LONGEST)
                        self.assertNotIn("answer", sent)
                        self.assertNotIn("gaps", sent)

    def test_the_first_gap_is_what_the_page_teaches(self) -> None:
        # Chosen by hand from the pages' names.
        for language, page_id, piece in (
            ("python", "string-length", "len"), ("java", "string-length", "length"), ("javascript", "first-loop", "++"),
            ("lisp", "first-loop", "dotimes"), ("bash", "sh-sort", "sort"), ("bash", "sh-for", "for"),
            ("bash", "sh-grep", "grep"), ("sql", "sql-aggregate", "COUNT"),
        ):
            with self.subTest(language=language, page=page_id):
                self.assertEqual(missing(language, page_id, 0), [piece])

    def test_a_name_is_shown_before_it_is_asked_for(self) -> None:
        for language in ("python", "javascript", "rust", "bash"):
            for page in fillgap.rounds(language):
                r = store.find(language, page.id, 2, 0)
                code = r.exercise.answer(language) or ""
                named = [t for t in fillgap.tokens(code, language) if t.kind == "name"]
                for g in r.gaps:
                    same = [t.start for t in named if t.text.lstrip("$") == g.text.lstrip("$")]
                    if len(same) > 1:
                        with self.subTest(language=language, page=page.id, gap=g.text):
                            self.assertGreater(g.start, same[0])

    def test_strings_and_comments_are_never_cut_in_half(self) -> None:
        for language, code, wanted in (
            ("python", 'print("a + b", x)  # x + 1', ["print", '"a + b"', "x"]),
            ("python", "f'{a}' ** 2", ["f'{a}'", "**", "2"]),
            ("rust", "let c: &'a str = 'x'; // no", ["let", "c", "&", "a", "str", "'x'"]),
            ("lisp", '(format t "~a" (car xs)) ; no', ["format", "t", '"~a"', "car", "xs"]),
            ("sql", "SELECT 'it''s' -- no", ["SELECT", "'it'", "'s'"]),
            ("bash", 'sort -rn "$f" | head -n 3 # no', ["sort", "-rn", "$f", "|", "head", "-n", "3"]),
        ):
            with self.subTest(code=code):
                self.assertEqual([t.text for t in fillgap.tokens(code, language)], wanted)


class PlayTests(unittest.TestCase):
    """Played for real, four programs at a time, in the languages that start in a blink."""

    def play(self, rounds: list[store.Round], judged) -> list[str]:
        with ThreadPoolExecutor(4) as many:
            return [said for said in many.map(judged, rounds) if said]

    def rounds(self, language: str, step: int, most: int | None = None) -> list[store.Round]:
        if run_code("", language=language)[2] == 127:
            return []
        here = fillgap.rounds(language)
        return [store.find(language, p.id, step, 0) for p in here[::max(1, len(here) // most) if most else 1]]

    def test_what_is_put_back_works(self) -> None:
        def judged(r: store.Round) -> str:
            got = r.check([g.text for g in r.gaps], helped=True)
            return "" if got["passed"] else f"{r.language} {r.page.id} step {r.step}: {got['stdout']} {got['stderr']}"

        some = [r for lang in QUICK for step in STEPS for r in self.rounds(lang, step, most=6)]
        self.assertGreater(len(some), 60)
        self.assertEqual(self.play(some, judged), [])

    def test_the_one_gap_always_matters(self) -> None:
        """If anything at all could be typed there, the round would teach nothing: see `fillgap.IDLE`."""
        def judged(r: store.Round) -> str:
            got = r.check(["zzqq"], helped=True)
            return f"{r.language} {r.page.id}: {r.gaps[0].text}" if got["passed"] else ""

        every = [r for lang in QUICK for r in self.rounds(lang, 0)]
        self.assertGreater(len(every), 300)
        self.assertEqual(self.play(every, judged), [])


class RouteTests(unittest.TestCase):
    """Played on Python's "How long is it" page: print(len("hello")), then with `print` and more missing."""

    def setUp(self) -> None:
        store._path().unlink(missing_ok=True)
        self.addCleanup(store._path().unlink, missing_ok=True)

    def post(self, action: str, **body) -> dict:
        return server.fillgap_action(action, FillGapRequest(**{"language": "python", "page": "string-length", **body}))

    def passed(self) -> list[bool]:
        got = server.fillgap_overview("python")
        return next(p["passed"] for p in got["pages"] if p["id"] == "string-length")

    def test_a_step_is_passed_once_and_kept(self) -> None:
        self.assertEqual(self.post("round")["around"], ["print(", '("hello"))'])
        self.assertEqual(self.passed(), [False] * 3)
        got = self.post("check", typed=["len"])
        self.assertEqual((got["passed"], got["new"], got["steps"]), (True, True, [True, False, False]))
        self.assertFalse(self.post("check", typed=["len"])["new"])
        self.assertEqual(self.passed(), [True, False, False])

    def test_any_piece_that_works_is_right(self) -> None:
        self.assertTrue(self.post("check", typed=[" len "])["passed"])
        self.assertTrue(self.post("check", typed=["(lambda word: 5)"])["passed"])

    def test_a_wrong_piece_says_what_happened(self) -> None:
        ran = self.post("check", typed=["str"])
        self.assertEqual((ran["passed"], ran["failed_to_run"], ran["stdout"]), (False, False, "hello\n"))
        broke = self.post("check", typed=["lenn"])
        self.assertTrue(broke["failed_to_run"])
        self.assertIn("lenn", broke["stderr"])
        self.assertEqual(self.passed(), [False] * 3)

    def test_a_round_with_a_piece_shown_passes_nothing(self) -> None:
        self.assertEqual(self.post("piece", typed=[""], show=True)["text"], "len")
        got = self.post("check", typed=["len"], helped=True)
        self.assertEqual((got["passed"], got["new"], got["steps"]), (True, False, [False] * 3))
        self.assertEqual(self.passed(), [False] * 3)

    def test_a_hint_starts_you_off_and_gives_nothing_more_away(self) -> None:
        got = self.post("piece", typed=[""])
        self.assertEqual((got["text"], got["hint"]), ("", "It starts with l and is 3 characters long."))
        self.assertTrue(self.post("piece", typed=["len"])["right"])

    def test_another_turn_is_another_program(self) -> None:
        first, second = (self.post("round", turn=t) for t in (0, 1))
        self.assertNotEqual(first["prompt"], second["prompt"])
        self.assertEqual(self.post("round", turn=first["programs"])["prompt"], first["prompt"])

    def test_what_makes_no_sense_is_refused(self) -> None:
        for action, body, status in (
            ("check", {"typed": [""]}, 400), ("check", {"typed": ["a", "b"]}, 400), ("check", {"typed": ["a\nb"]}, 400),
            ("check", {"typed": ["x" * 201]}, 400), ("piece", {"typed": [""], "gap": 5}, 404), ("round", {"step": 3}, 404),
            ("round", {"step": -1}, 404), ("round", {"turn": -1}, 404), ("round", {"page": "nope"}, 404), ("eat", {}, 404),
        ):
            with self.subTest(action=action, body=body):
                with self.assertRaises(HTTPException) as refused:
                    self.post(action, **body)
                self.assertEqual(refused.exception.status_code, status)

    def test_a_damaged_file_is_not_the_end(self) -> None:
        store._path().parent.mkdir(parents=True, exist_ok=True)
        for text in ('{"python": 3}', '{"python": {"string-length": []}}', "[]"):
            with self.subTest(text=text):
                store._path().write_text(text, encoding="utf-8")
                self.assertEqual(self.passed(), [False] * 3)
                self.assertTrue(self.post("check", typed=["len"])["new"])
                self.assertEqual(self.passed(), [True, False, False])
