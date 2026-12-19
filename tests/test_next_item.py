"""The Next button's rule (web/src/lib/nextItem.ts), bundled with esbuild and run in node.

Same method as tests/test_quests_ui.py; the expected answers are written by hand here. Also checks that every
list-of-exercises tab puts a NextButton in its action row.
"""

from __future__ import annotations

import atexit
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
import * as m from "./nextItem.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args) ?? null)));
"""

# The tabs whose action row carries Next (the Workbook has its own Next, Gotchas and Brain Drills theirs).
TABS = ("Styles", "Drills", "Predict", "Katas", "Magnets", "Errors", "TraceValue", "FlutterMode", "RegexMode",
        "Puzzles", "BugHunt", "CaseFiles", "Tickets")


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="next_item_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "nextItem.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'nextItem.mjs'}", "--log-level=error"],
        capture_output=True, text=True, timeout=120,
    )
    assert built.returncode == 0, built.stderr
    (tmp / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    return tmp


def calls(*pairs):
    tmp = _bundle_dir()
    path = tmp / "calls.json"
    path.write_text(json.dumps([{"fn": fn, "args": list(args)} for fn, *args in pairs]), encoding="utf-8")
    ran = subprocess.run([NODE, str(tmp / "harness.mjs"), str(path)], capture_output=True, text=True,
                         encoding="utf-8", timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)


def ids(*names):
    return [{"id": n} for n in names]


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild (run npm install in web/)")
class NextInList(unittest.TestCase):
    def test_next_is_the_one_below_and_wraps_to_the_top(self):
        got = calls(
            ("nextInList", ids("a", "b", "c"), "a"),
            ("nextInList", ids("a", "b", "c"), "b"),
            ("nextInList", ids("a", "b", "c"), "c"),
        )
        self.assertEqual([g["id"] for g in got], ["b", "c", "a"])

    def test_nothing_to_go_to_with_fewer_than_two(self):
        self.assertEqual(calls(("nextInList", ids("a"), "a"), ("nextInList", [], "")), [None, None])

    def test_a_current_id_not_in_the_list_starts_at_the_top(self):
        self.assertEqual(calls(("nextInList", ids("a", "b"), "gone"))[0]["id"], "a")


class EveryTabHasNext(unittest.TestCase):
    def test_each_list_tab_renders_a_next_button_inside_its_action_row(self):
        for tab in TABS:
            src = (WEB / "src" / "components" / f"{tab}.tsx").read_text(encoding="utf-8")
            with self.subTest(tab=tab):
                self.assertIn('import NextButton from "./NextButton";', src)
                self.assertEqual(src.count("<NextButton"), 1)


if __name__ == "__main__":
    unittest.main()
