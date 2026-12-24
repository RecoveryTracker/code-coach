"""Fill the gap: the screen's pure rules (web/src/lib/fillgap.ts), bundled with esbuild and run in node.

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
import * as m from "./fillgap.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="fillgap_ui_test_"))
    unittest.addModuleCleanup(shutil.rmtree, tmp, ignore_errors=True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "fillgap.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'fillgap.mjs'}", "--log-level=error"],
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


def page(id="a", passed=(False, False, False), tier="beginner", number=6, name="Your first loop"):
    return {"id": id, "number": number, "name": name, "tier": tier, "passed": list(passed)}


def checked(**more):
    return {"passed": True, "problem": "", "failed_to_run": False, **more}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class FillGapRules(unittest.TestCase):
    def test_where_it_opens(self):
        done, fresh = page("a", (True, True, True)), page("b", (True, False, False))
        self.assertEqual(call("firstPage", [done, fresh], None), "b")
        self.assertEqual(call("firstPage", [done, fresh], "a"), "a")
        self.assertEqual(call("firstPage", [done, fresh], "gone"), "b")
        self.assertEqual(call("firstPage", [done], None), "a")
        self.assertIsNone(call("firstPage", [], "a"))
        self.assertEqual(call("firstStep", fresh), 1)
        self.assertEqual(call("firstStep", done), 2)

    def test_what_comes_after(self):
        self.assertEqual(call("after", 0, 3, False), {"kind": "step", "step": 1})
        self.assertEqual(call("after", 2, 3, False), {"kind": "workbook"})
        self.assertEqual(call("after", 0, 3, True), {"kind": "again"})

    def test_enter_goes_to_the_next_empty_gap(self):
        self.assertEqual(call("nextEmpty", ["a", "", ""], 1), 2)
        self.assertEqual(call("nextEmpty", ["", "b", "c"], 1), 0)
        self.assertEqual(call("nextEmpty", ["a", " ", "c"], 1), 1)
        self.assertIsNone(call("nextEmpty", ["a", "b"], 0))

    def test_an_empty_box_does_not_say_how_long_the_piece_is(self):
        self.assertEqual([call("boxWidth", t) for t in ("", "abc", "sorted")], [4, 4, 7])

    def test_the_page_list(self):
        self.assertEqual(call("pageLabel", page()), "6. Your first loop")
        self.assertEqual(call("pageLabel", page(passed=(True, False, True))), "6. Your first loop  ✓·✓")
        a, b, c = page("a"), page("b", tier="advanced"), page("c")
        self.assertEqual(call("sections", [a, b, c]), [{"tier": "beginner", "pages": [a, c]},
                                                       {"tier": "advanced", "pages": [b]}])
        self.assertEqual(call("neighbour", [a, b, c], "b", -1), "a")
        self.assertIsNone(call("neighbour", [a, b, c], "c", 1))

    def test_the_verdict(self):
        self.assertEqual(call("verdict", checked(), False), "That works.")
        self.assertIn("another one", call("verdict", checked(), True))
        self.assertIn("something else", call("verdict", checked(passed=False), False))
        self.assertIn("did not run", call("verdict", checked(passed=False, failed_to_run=True), False))
        self.assertEqual(call("verdict", checked(passed=False, problem="big is not defined"), False),
                         "big is not defined")


if __name__ == "__main__":
    unittest.main()
