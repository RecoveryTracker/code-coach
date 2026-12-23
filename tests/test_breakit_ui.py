"""Break it: the screen's pure rules (web/src/lib/breakit.ts), bundled with esbuild and run in node.

Same method as tests/test_weblab_ui.py; the expected answers are written by hand here.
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

WEB = Path(__file__).resolve().parent.parent / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HARNESS = """
import * as m from "./breakit.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="breakit_ui_test_"))
    unittest.addModuleCleanup(shutil.rmtree, tmp, ignore_errors=True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "breakit.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'breakit.mjs'}", "--log-level=error"],
        capture_output=True, text=True, timeout=120,
    )
    assert built.returncode == 0, built.stderr
    (tmp / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    return tmp


def call(fn, *args):
    tmp = _bundle_dir()
    path = tmp / "calls.json"
    path.write_text(json.dumps([{"fn": fn, "args": list(args)}]), encoding="utf-8")
    ran = subprocess.run([NODE, str(tmp / "harness.mjs"), str(path)], capture_output=True, text=True,
                         encoding="utf-8", timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)[0]


OPEN = {"state": "open", "hint": ""}
HINTED = {"state": "open", "hint": "Try nothing."}
BIG = {"state": "found", "hint": "", "size": 7, "best": 3}
SMALL = {"state": "found", "hint": "", "size": 3, "best": 3}
SHOWN = {"state": "shown", "hint": "x", "size": 0, "best": 3}


def rnd(*cracks, id="a"):
    return {"id": id, "cracks": list(cracks)}


def attempt(**more):
    return {"broke": True, "how": "wrong", "size": 4, "new": [], "smaller": [], "titles": ["A tie"], **more}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class BreakItRules(unittest.TestCase):
    def test_marks(self):
        r = rnd(SMALL, BIG, SHOWN, OPEN)
        self.assertEqual(call("marks", r), "★●–○")
        self.assertEqual(call("marksLabel", r), "2 of 4 found, 1 with the smallest input")
        self.assertEqual(call("marksLabel", rnd(OPEN)), "0 of 1 found")

    def test_a_shown_crack_finishes_the_round_but_is_not_the_smallest(self):
        self.assertTrue(call("isDone", rnd(SHOWN, BIG)))
        self.assertFalse(call("isDone", rnd(SHOWN, HINTED)))
        self.assertFalse(call("isSmallest", SHOWN))

    def test_the_goal_line(self):
        for cracks, want in [
            ([OPEN], "There is 1 way to break it."),
            ([OPEN, OPEN], "There are 2 ways to break it."),
            ([BIG, OPEN], "1 of 2 found. One more is hiding."),
            ([BIG, SMALL], "Fully broken. Can you do it with less?"),
            ([SMALL, SMALL], "Fully broken, with the smallest inputs possible."),
            ([SHOWN, SMALL], "All ways found."),
        ]:
            self.assertEqual(call("goalLine", rnd(*cracks)), want)

    def test_help_is_a_hint_first_and_then_the_answer(self):
        self.assertEqual(call("helpFor", rnd(OPEN, OPEN)), "hint")
        self.assertEqual(call("helpFor", rnd(HINTED, OPEN)), "show")
        self.assertIsNone(call("helpFor", rnd(SHOWN, BIG)))

    def test_the_verdict_says_how_it_broke(self):
        self.assertEqual(call("verdict", attempt(broke=False, how="")), "It held.")
        self.assertEqual(call("verdict", attempt()), "Wrong answer!")
        self.assertEqual(call("verdict", attempt(how="error")), "It crashed!")
        self.assertEqual(call("verdict", attempt(how="changed")), "It changed your list!")
        self.assertEqual(call("verdict", attempt(how="forever")), "It never came back!")

    def test_what_a_try_was_worth(self):
        self.assertEqual(call("worth", attempt(broke=False)), "")
        self.assertEqual(call("worth", attempt(new=["a"])), "A new way in.")
        self.assertEqual(call("worth", attempt(new=["a", "b"], titles=["A tie", "Zero"])),
                         "2 new cracks with one input: A tie and Zero.")
        self.assertEqual(call("worth", attempt(smaller=["A tie"])), "Smaller than before: 4 characters.")
        self.assertEqual(call("worth", attempt()), "You know this one: A tie.")
        self.assertEqual(call("worth", attempt(titles=[])), "A way in that isn't on our list. Nice.")

    def test_which_round_comes_next(self):
        rounds = [rnd(OPEN, id="a"), rnd(BIG, id="b"), rnd(OPEN, id="c")]
        self.assertEqual(call("nextRound", rounds, "a"), "c")
        self.assertEqual(call("nextRound", rounds, "c"), "a")
        self.assertIsNone(call("nextRound", [rnd(BIG, id="a")], "a"))
        self.assertEqual(call("firstRound", rounds, "b"), "b")
        self.assertEqual(call("firstRound", rounds[1:], "gone"), "c")
        self.assertIsNone(call("firstRound", [], None))


if __name__ == "__main__":
    unittest.main()
