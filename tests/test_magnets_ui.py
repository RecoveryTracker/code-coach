"""Code Magnets: the screen's pure rules (web/src/lib/magnets.ts) and the payload.

Same method as tests/test_brain_round.py: bundle the TypeScript with the
esbuild already in web/node_modules and run it in node. The cases are plain
data; the expected answers below are worked out by hand here.
"""

from __future__ import annotations

import functools
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from tests.esbuild_cmd import esbuild_argv

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HARNESS = """
import * as m from "./magnets.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => ({ result: m[c.fn](...c.args), args: c.args }))));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="magnets_ui_test_"))
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "magnets.ts"), "--bundle",
         "--format=esm", "--platform=node", f"--outfile={tmp / 'magnets.mjs'}",
         "--log-level=error"],
        capture_output=True, text=True, timeout=120,
    )
    assert built.returncode == 0, built.stderr
    (tmp / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    return tmp


def call(fn: str, *args):
    return call_full(fn, *args)["result"]


def call_full(fn: str, *args):
    tmp = _bundle_dir()
    (tmp / "calls.json").write_text(json.dumps([{"fn": fn, "args": list(args)}]), encoding="utf-8")
    ran = subprocess.run([NODE, str(tmp / "harness.mjs"), str(tmp / "calls.json")],
                         capture_output=True, text=True, timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)[0]


def piece(key, text, stage, at):
    return {"key": key, "text": text, "stage": stage, "at": at}


# Program: stage 0 = [A, B], stage 1 = [C, D, E]; key = its own number.
A, B, C, D, E = (piece(0, "a", 0, 0), piece(1, "b", 0, 1), piece(2, "c", 1, 0),
                 piece(3, "d", 1, 1), piece(4, "e", 1, 2))


def board(tray, s0, s1):
    return {"tray": tray, "bins": [{"label": "one", "size": 2, "pieces": s0},
                                   {"label": "two", "size": 3, "pieces": s1}]}


def texts(b, i):
    return [p["text"] for p in b["bins"][i]["pieces"]]


# Stage two is order-fixed (it holds an indented line); stage one is flush-left.
P = piece(0, "p", 0, 0)
Q = piece(1, "q", 0, 1)
R = piece(2, "r", 1, 0)
S = piece(3, "    s", 1, 1)
T = piece(4, "t", 1, 2)


def board2(tray, s0, s1):
    return board(tray, s0, s1)


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild")
class HintTests(unittest.TestCase):
    def test_a_line_in_the_wrong_stage_is_a_mistake(self):
        # c belongs to stage two but sits in stage one.
        self.assertEqual(call("mistakes", board([B], [A, C], [D, E])), [2])

    def test_mistakes_are_reported_top_to_bottom(self):
        # e wrong in stage one, a wrong in stage two.
        self.assertEqual(call("mistakes", board([], [E, B], [A, C, D])), [4, 0])

    def test_loose_magnets_are_never_wrong(self):
        self.assertEqual(call("mistakes", board([A, B, C, D, E], [], [])), [])

    def test_a_correct_board_has_no_mistakes(self):
        self.assertEqual(call("mistakes", board([], [A, B], [C, D, E])), [])

    def test_a_valid_alternative_order_is_never_marked(self):
        # Stage one (flush-left statements) in either order is fine.
        self.assertEqual(call("mistakes", board([], [B, A], [C, D, E])), [])
        self.assertEqual(call("mistakes", board([], [P, Q], [R, S, T])), [])
        self.assertEqual(call("mistakes", board([], [Q, P], [R, S, T])), [])

    def test_order_inside_a_fixed_stage_is_checked(self):
        # Stage two has an indented line, so r must come before s.
        self.assertEqual(call("mistakes", board([], [P, Q], [S, R, T])), [2])

    def test_equal_lines_are_interchangeable(self):
        x0, x1 = piece(0, "}", 0, 1), piece(1, "}", 1, 0)
        top = piece(2, "f", 0, 0)
        b = {"tray": [], "bins": [{"label": "o", "size": 2, "pieces": [top, x1]},
                                  {"label": "t", "size": 1, "pieces": [x0]}]}
        self.assertEqual(call("mistakes", b), [])

    def test_an_extra_line_in_a_stage_is_wrong(self):
        self.assertEqual(call("mistakes", board([D, E], [A, B, C], [])), [2])

    def test_the_status_lines(self):
        self.assertEqual(call("hintStatus", board([C], [A, B], []), 0),
                         "Every placed line is right; keep placing.")
        self.assertEqual(call("hintStatus", board([], [A, B], [C, D, E]), 0),
                         "No mistakes left among the placed lines.")
        self.assertEqual(call("hintStatus", board([], [A, C], [B, D, E]), 2),
                         "That is every mistake among the placed lines.")

    def test_each_press_marks_one_more_until_none_are_left_and_counts(self):
        b = board([], [E, B], [A, C, D])  # two mistakes: e, then a
        st = {"revealed": 0, "clean": False, "hints": 0}
        seen = []
        for _ in range(5):
            st = call("hintPress", b, st)
            seen.append((st["revealed"], st["clean"], st["hints"]))
        # 1 mistake, 2 mistakes, "that is every mistake" (counted once), then no change.
        self.assertEqual(seen, [(1, False, 1), (2, False, 2), (2, True, 3), (2, True, 3), (2, True, 3)])

    def test_hinting_never_changes_the_arrangement(self):
        for b in (board([B], [A, C], [D, E]), board([], [E, B], [A, C, D])):
            got = call_full("mistakes", b)
            self.assertEqual(got["args"], [b])


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild")
class MarksTests(unittest.TestCase):
    def test_a_stage_is_right_when_its_set_of_lines_is_right(self):
        self.assertEqual(call("stageMarks", board([], [A, B], [C, D, E])), [True, True])

    def test_order_inside_a_stage_is_ignored(self):
        self.assertEqual(call("stageMarks", board([], [B, A], [E, C, D])), [True, True])

    def test_a_wrong_or_missing_line_marks_only_its_stage(self):
        self.assertEqual(call("stageMarks", board([], [A, C], [B, D, E])), [False, False])
        self.assertEqual(call("stageMarks", board([E], [A, B], [C, D])), [True, False])

    def test_identical_text_counts_whichever_copy_it_is(self):
        x0, x1 = piece(0, "}", 0, 0), piece(1, "}", 1, 0)
        b = {"tray": [], "bins": [{"label": "o", "size": 1, "pieces": [x1]},
                                  {"label": "t", "size": 1, "pieces": [x0]}]}
        self.assertEqual(call("stageMarks", b), [True, True])


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild")
class SmallRulesTests(unittest.TestCase):
    def test_the_solved_message_counts_every_clue(self):
        self.assertEqual(call("cluesLabel", 0, False), "with no clues")
        self.assertEqual(call("cluesLabel", 1, False), "with 1 hint")
        self.assertEqual(call("cluesLabel", 3, False), "with 3 hints")
        self.assertEqual(call("cluesLabel", 0, True), "with the output shown")
        self.assertEqual(call("cluesLabel", 1, True), "with 1 hint, output shown")
        self.assertEqual(call("cluesLabel", 2, True), "with 2 hints, output shown")

    def test_the_o_key_follows_the_h_key_rules(self):
        o = {"key": "o", "target": {"tagName": "BODY"}}
        self.assertTrue(call("isOutputKey", o))
        self.assertTrue(call("isOutputKey", {**o, "key": "O"}))
        self.assertFalse(call("isOutputKey", {**o, "key": "h"}))
        self.assertFalse(call("isHintKey", o))
        for mod in ("ctrlKey", "altKey", "metaKey", "repeat"):
            self.assertFalse(call("isOutputKey", {**o, mod: True}))
        for tag in ("INPUT", "TEXTAREA", "SELECT"):
            self.assertFalse(call("isOutputKey", {"key": "o", "target": {"tagName": tag}}))
        self.assertFalse(call("isOutputKey", {"key": "o", "target": {"tagName": "DIV", "isContentEditable": True}}))

    def test_line_counts_and_slots(self):
        self.assertEqual(call("linesLabel", 1), "1 line")
        self.assertEqual(call("linesLabel", 3), "3 lines")
        self.assertEqual(call("emptySlots", {"label": "x", "size": 3, "pieces": [A]}), 2)
        self.assertEqual(call("emptySlots", {"label": "x", "size": 1, "pieces": [A, B]}), 0)

    def test_the_h_key_rules(self):
        h = {"key": "h", "target": {"tagName": "BODY"}}
        self.assertTrue(call("isHintKey", h))
        self.assertTrue(call("isHintKey", {**h, "key": "H"}))
        self.assertFalse(call("isHintKey", {**h, "ctrlKey": True}))
        self.assertFalse(call("isHintKey", {**h, "altKey": True}))
        self.assertFalse(call("isHintKey", {**h, "metaKey": True}))
        self.assertFalse(call("isHintKey", {**h, "key": "j"}))
        for tag in ("INPUT", "TEXTAREA", "SELECT"):
            self.assertFalse(call("isHintKey", {"key": "h", "target": {"tagName": tag}}))
        self.assertFalse(call("isHintKey", {"key": "h", "target": {"tagName": "DIV", "isContentEditable": True}}))


class PayloadTests(unittest.TestCase):
    def test_the_payload_carries_expect_sizes_and_each_magnets_place(self):
        from code_coach.api import server
        from code_coach.magnets import magnet

        rows = [r for f in server.magnet_list()["families"] for r in f["magnets"]]
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(magnet=row["id"]):
                real = magnet(row["id"])
                self.assertEqual(row["expect"], real.expect.strip())
                self.assertEqual(row["sizes"], [c for _, c in real.plan])
                self.assertEqual(len(row["slots"]), len(row["pieces"]))
                # Putting every piece at its slot rebuilds the program.
                rebuilt: dict[tuple[int, int], str] = {}
                for text, slot in zip(row["pieces"], row["slots"]):
                    self.assertNotIn((slot["stage"], slot["at"]), rebuilt)
                    rebuilt[(slot["stage"], slot["at"])] = text
                lines = [rebuilt[k] for k in sorted(rebuilt)]
                self.assertEqual(lines, list(real.pieces))
                for stage, size in enumerate(row["sizes"]):
                    self.assertEqual(
                        sum(1 for s in row["slots"] if s["stage"] == stage), size)


if __name__ == "__main__":
    unittest.main()
