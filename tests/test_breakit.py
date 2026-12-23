"""Break it: every round is run for real, on every small input there is, and held to its promise and its cracks.

The search is what makes "as small as it gets" true: for each round it lists the inputs (over a small alphabet) that
are shorter than each crack's own smallest one, runs the code on them all, and none may open that crack.
"""

from __future__ import annotations

import functools
import itertools
import json
import shutil
import subprocess
import unittest
from concurrent.futures import ThreadPoolExecutor

from code_coach import breakit
from code_coach.api import server
from code_coach.api.schemas import BreakItRequest
from code_coach.breakit import content_js, store
from code_coach.breakit.run import run_many, run_one

NODE = shutil.which("node")

#: Answers worked out by hand from each promise: round -> [(arguments, answer)]. Every round needs one.
BY_HAND = {
    "py-average": [(([1, 2, 6],), 3), (([],), 0)],
    "py-biggest": [(([3, 9, 4],), 9), (([-5, -2],), -2)],
    "py-ticket": [((4,), 0), ((5,), 8), ((17,), 8), ((18,), 12), ((64,), 12), ((65,), 6)],
    "py-initials": [(("ada lovelace",), "AL"), (("  ada  b ",), "AB"), (("",), "")],
    "py-zeros": [(([0, 4, 0, 0, 5],), [4, 5])],
    "py-second": [(([5, 5, 3],), 3), (([5],), None), (([1, 7, 4],), 4)],
    "py-mirror": [(("Never odd or even",), True), (("ab",), False)],
    "py-chunks": [(([1, 2, 3], 2), [[1, 2], [3]]), (([1, 2], 1), [[1], [2]]), (([], 3), [])],
    "py-leap": [((2000,), True), ((1900,), False), ((2024,), True), ((2023,), False)],
    "py-median": [(([5, 1, 3],), 3), (([4, 1, 3, 2],), 2.5)],
    "py-capitals": [(("it's NASA  time",), "It's NASA  Time")],
    "py-search": [(([2, 4, 6], 6), 2), (([2, 4, 6], 5), -1)],
    "py-password": [(("A0aaaaaa",), True), (("A0aaaaa",), False), (("a0aaaaaa",), False), (("Aaaaaaaa",), False)],
    "js-dashes": [(("a b c",), "a-b-c")],
    "js-has": [(([3, 4], 3), True), (([3, 4], 5), False)],
    "js-spread": [(([3, 9, 4],), 6), (([],), 0)],
    "js-digits": [((123,), 6), ((-12,), 3)],
    "js-discount": [((200, None), 180), ((200, 0), 200), ((200, 25), 150)],
    "js-last": [(([1, 2, 3], 2), [2, 3]), (([1, 2], 9), [1, 2]), (([1, 2], 0), [])],
    "js-shorten": [(("abcdef", 6), "abcdef"), (("abcdef", 5), "ab...")],
    "js-sort": [(([10, 9, -1, -2],), [-2, -1, 9, 10])],
    "js-same": [((["a", "b"], ["a", "b"]), True), (([], [""]), False)],
    "js-seen": [((["a", "b", "a"], "a"), 2), (([], "toString"), 0)],
}

#: What the search builds inputs from: (numbers, characters).
ALPHABET = {
    "py-initials": ((), "a A"), "py-mirror": ((), "aAb "), "py-capitals": ((), "aA' 1"),
    "py-password": ((), "A01"), "js-dashes": ((), "a -"), "js-same": ((), "a,"), "js-shorten": ((0, 1, 2, 3, 4), "a."),
    # Nothing shorter than the shortest built-in name can be one, and node gives the list of them (below).
    "js-seen": ((), "a"),
}
NUMBERS = (-2, -1, 0, 1, 2, 3, 4, 5, 9, 10, 11)


def _values(kind: str, room: int, numbers, letters):
    """Every value of a kind that takes up to `room` characters."""
    if kind == "int?":
        yield from ([None] if room >= 4 else [])
        kind = "int"
    if kind == "int":
        yield from (n for n in numbers if len(str(n)) <= room)
    elif kind == "text":
        for n in range(0, room - 1):
            yield from ("".join(t) for t in itertools.product(letters, repeat=n))
    else:
        inner = "int" if kind == "ints" else "text"
        least = 1 if inner == "int" else 2

        def lists(left):
            yield []
            for first in _values(inner, left, numbers, letters):
                rest_room = left - len(json.dumps(first)) - 1
                if rest_room >= least:
                    yield from ([first, *rest] for rest in lists(rest_room))
                else:
                    yield [first]

        if room >= 2:
            yield from lists(room - 2)


def _inputs(r, longest: int):
    """Every input the promise covers of at most `longest` characters."""
    numbers, letters = ALPHABET.get(r.id, (NUMBERS, ""))
    if r.types == ("int",):  # one number: all of them
        numbers = range(-10 ** (longest - 1) + 1, 10 ** longest)

    def build(kinds, left):
        if not kinds:
            yield ()
            return
        for v in _values(kinds[0], left, numbers, letters):
            used = len(json.dumps(v, separators=(",", ":"))) + (1 if len(kinds) > 1 else 0)
            if used <= left:
                yield from ((v, *rest) for rest in build(kinds[1:], left - used))

    return [a for a in build(r.types, longest) if not breakit.refusal(r, a)]


def _playable(r) -> bool:
    return r.language == "python" or NODE is not None


@functools.cache
def _search(round_id: str):
    """[(input, how it went)] for every input up to the longest of the round's smallest ones."""
    r = breakit.get(round_id)
    longest = max(3 if r.types == ("int",) else 5, *(breakit.size(c.smallest) for c in r.cracks))
    forever = [c for c in r.cracks if c.hangs]
    inputs = [a for a in _inputs(r, longest) if not any(c.when(*a) for c in forever)]
    # In batches: the runner caps a program's output. Side by side: each batch is its own process.
    batches = [inputs[i:i + 700] for i in range(0, len(inputs), 700)]
    with ThreadPoolExecutor(4) as pool:
        return list(zip(inputs, itertools.chain.from_iterable(pool.map(lambda b: run_many(r, b), batches))))


class RoundTests(unittest.TestCase):
    def test_every_file_loads_and_ids_are_unique(self):
        ids = [r.id for r in breakit.rounds()]
        self.assertEqual(breakit.LOAD_ERRORS, {})
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual({r.language for r in breakit.rounds()}, set(breakit.LANGUAGES))

    def test_the_promise_is_kept_by_the_oracle(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                self.assertTrue(BY_HAND.get(r.id), "needs answers worked out by hand")
                for args, want in BY_HAND[r.id]:
                    self.assertEqual(breakit.refusal(r, args), "")
                    self.assertEqual(breakit.oracle(r, args), want, args)

    def test_each_smallest_input_opens_its_crack_for_real(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                for c in r.cracks:
                    self.assertEqual(breakit.refusal(r, c.smallest), "")
                    self.assertIn(c.kit, breakit.KIT)
                    got = run_one(r, c.smallest)
                    self.assertTrue(got.broke, c.id)
                    self.assertEqual(got.how == "forever", c.hangs)
                    self.assertIn(c, breakit.cracks_opened(r, c.smallest))

    def test_nothing_smaller_opens_a_crack(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                tried = _search(r.id)
                self.assertGreater(len(tried), 3)
                for c in r.cracks:
                    best = breakit.size(c.smallest)
                    smaller = [a for a, t in tried if breakit.size(a) < best and t.broke and c.when(*a)]
                    self.assertEqual(smaller, [], f"{c.id}: its smallest is {best}")
                    if c.hangs:
                        self.assertEqual([a for a in _inputs(r, best - 1) if c.when(*a)], [])

    def test_every_break_is_one_of_the_cracks(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                lost = [(a, t.got, t.want) for a, t in _search(r.id) if t.broke and not breakit.cracks_opened(r, a)]
                self.assertEqual(lost[:5], [])

    def test_ordinary_inputs_hold(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                self.assertTrue(any(not t.broke for _, t in _search(r.id)), "it should work most of the time")

    def test_no_two_cracks_are_the_same_one(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                broke = [a for a, t in _search(r.id) if t.broke] + [c.smallest for c in r.cracks]
                opened = [tuple(c.when(*a) for a in broke) for c in r.cracks]
                self.assertEqual(len(set(opened)), len(opened))

    def test_words_are_short_and_say_nothing_early(self):
        for r in filter(_playable, breakit.rounds()):
            with self.subTest(round=r.id):
                self.assertLessEqual(max(map(len, r.code.splitlines())), 76)
                self.assertIn(r.name, r.code)
                for c in r.cracks:
                    self.assertTrue(20 <= len(c.hint) <= 160, c.id)
                    self.assertTrue(60 <= len(c.why) <= 360, c.id)

    @unittest.skipUnless(NODE, "needs node")
    def test_the_built_in_names_are_nodes(self):
        out = subprocess.run([NODE, "-p", "JSON.stringify(Object.getOwnPropertyNames(Object.prototype))"],
                             capture_output=True, text=True, timeout=30).stdout
        self.assertEqual(set(json.loads(out)), content_js.BUILT_IN_NAMES)
        self.assertEqual(min(map(len, content_js.BUILT_IN_NAMES)), len("valueOf"))

    @unittest.skipUnless(NODE, "needs node")
    def test_every_built_in_name_breaks_the_counter(self):
        r = breakit.get("js-seen")
        tried = run_many(r, [([], n) for n in sorted(content_js.BUILT_IN_NAMES)])
        self.assertTrue(all(t.broke for t in tried))


class InputTests(unittest.TestCase):
    def refused(self, round_id, text):
        with self.assertRaises(breakit.BadInput) as e:
            breakit.read_input(breakit.get(round_id), text)
        return str(e.exception)

    def test_an_input_outside_the_promise_is_refused_not_a_break(self):
        self.assertIn("at least one", self.refused("py-biggest", "[]"))
        self.assertIn("0 to 120", self.refused("py-ticket", "-1"))
        self.assertIn("whole number", self.refused("py-ticket", "True"))
        self.assertIn("whole number", self.refused("py-ticket", "NaN"))
        self.assertIn("list of whole numbers", self.refused("py-average", '["a"]'))
        self.assertIn("sorted", self.refused("py-search", "[2, 1], 1"))
        self.assertIn("plain characters", self.refused("js-dashes", '"\u00e9"'))
        self.assertIn("under a billion", self.refused("js-digits", "-99999999999"))
        self.refused("py-average", "__import__('os')")
        self.refused("py-average", "")

    def test_size_ignores_optional_spaces(self):
        self.assertEqual(breakit.size(([1, 2],)), 5)
        self.assertEqual(breakit.size(([], "")), 5)
        self.assertEqual(breakit.size((17,)), 2)

    def test_values_are_written_the_languages_way(self):
        self.assertEqual(breakit.show_call(breakit.get("js-discount"), (1, None)), "price(1, null)")
        self.assertEqual(breakit.show_call(breakit.get("py-mirror"), ("a",)), "is_mirror('a')")


class StoreTests(unittest.TestCase):
    def setUp(self):
        store._path().unlink(missing_ok=True)
        self.addCleanup(store._path().unlink, missing_ok=True)

    def go(self, round_id, text):
        return server.breakit_try(BreakItRequest(id=round_id, input=text))

    def test_a_crack_is_new_once_and_keeps_the_smallest(self):
        first = self.go("py-zeros", "[1, 0]")
        self.assertEqual((first["broke"], first["how"], first["new"]), (True, "changed", ["changed"]))
        self.assertEqual(first["round"]["cracks"][1]["size"], 5)
        again = self.go("py-zeros", "[0]")
        self.assertEqual((again["new"], again["smaller"]), ([], ["It changes your list"]))
        bigger = self.go("py-zeros", "[0, 7, 8]")
        self.assertEqual((bigger["new"], bigger["smaller"]), ([], []))
        crack = bigger["round"]["cracks"][1]
        self.assertEqual((crack["size"], crack["best"], crack["call"]), (3, 3, "remove_zeros([0])"))
        self.assertEqual(bigger["round"]["tries"], 3)

    def test_a_refused_input_is_not_a_try(self):
        self.assertTrue(self.go("py-biggest", "[]")["refused"])
        self.assertEqual(store.round_payload(breakit.get("py-biggest"))["tries"], 0)

    def test_a_loop_that_never_ends_is_a_break(self):
        got = self.go("py-search", "[0], 1")
        self.assertEqual((got["how"], got["new"]), ("forever", ["forever"]))

    def test_an_open_crack_gives_nothing_away(self):
        for language in breakit.LANGUAGES:
            page = json.dumps(server.breakit_overview(language))
            for r in breakit.rounds():
                for c in r.cracks:
                    for secret in (c.title, c.why, c.hint):
                        self.assertNotIn(json.dumps(secret)[1:-1], page, r.id)

    def test_a_sealed_round_opens_after_the_first_break(self):
        r = breakit.get("py-password")
        self.assertEqual(store.round_payload(r)["code"], "")
        self.assertEqual(self.go(r.id, '"abc"')["round"]["code"], "")
        self.assertEqual(self.go(r.id, '"A1aaaaaa"')["round"]["code"], r.code)

    def test_hints_come_first_and_a_shown_crack_never_counts(self):
        r = breakit.get("py-average")
        self.assertEqual(store.reveal(r)["cracks"][0]["state"], "open")
        self.assertEqual(store.hint(r)["cracks"][0]["hint"], r.cracks[0].hint)
        self.assertEqual(store.reveal(r)["cracks"][0]["state"], "shown")
        self.assertEqual(self.go(r.id, "[]")["new"], [])
        self.assertFalse(any(k["found"] for k in store.overview("python")["kit"]))

    def test_the_kit_fills_as_ideas_are_used(self):
        self.go("py-average", "[]")
        self.assertEqual([k["name"] for k in store.overview("javascript")["kit"] if k["found"]], ["Nothing at all"])

    def test_languages_and_unknown_rounds(self):
        self.assertEqual(server.breakit_overview("typescript")["language"], "javascript")
        self.assertEqual(server.breakit_overview("rust")["rounds"], [])
        with self.assertRaises(server.HTTPException):
            self.go("nope", "1")

    def test_a_damaged_file_is_survived(self):
        store._path().parent.mkdir(parents=True, exist_ok=True)
        store._path().write_text('{"py-average": {"tries": "x", "found": [], "shown": null}, "py-zeros": 4}')
        self.assertTrue(self.go("py-average", "[]")["new"])


if __name__ == "__main__":
    unittest.main()
