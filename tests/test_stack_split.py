"""The Workbook's stacked-layout divider: web/src/lib/stackSplit.ts, bundled with esbuild and run in node.

The rules: the page list's height is held between a 72 px sliver and the room left once the exercise below keeps
180 px; arrow keys move it 24 px (96 with Shift), Home and End go to the smallest and largest; a saved height reads
back only as a positive number. Expected values worked out by hand here. The stylesheet must show the divider only
once the layout has stacked.
"""

from __future__ import annotations

import atexit
import functools
import json
import re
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
import * as m from "./split.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args.map((a) => a === "NaN" ? NaN : a)) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="stack_split_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "stackSplit.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'split.mjs'}", "--log-level=error"],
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


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild")
class StackSplitTests(unittest.TestCase):
    def test_the_height_stays_between_a_sliver_and_room_for_the_exercise(self):
        # A 600 px area: at most 600 - 180 = 420, at least 72.
        got = calls(("clampListHeight", 200, 600), ("clampListHeight", 10, 600), ("clampListHeight", 500, 600),
                    ("clampListHeight", 150.6, 600), ("clampListHeight", "NaN", 600),
                    ("clampListHeight", 100, 200))
        # NaN falls back to the old fixed size, 32% of the area (192); a 200 px area has room only for the sliver.
        self.assertEqual(got, [200, 72, 420, 151, 192, 72])

    def test_keys_on_the_divider(self):
        got = calls(("keyHeight", "ArrowUp", False, 200, 600), ("keyHeight", "ArrowDown", True, 200, 600),
                    ("keyHeight", "ArrowDown", False, 410, 600), ("keyHeight", "Home", False, 200, 600),
                    ("keyHeight", "End", False, 200, 600), ("keyHeight", "a", False, 200, 600))
        self.assertEqual(got, [176, 296, 420, 72, 420, None])

    def test_a_saved_height_reads_back_only_as_a_positive_number(self):
        got = calls(("parseHeight", "240"), ("parseHeight", "abc"), ("parseHeight", "-5"), ("parseHeight", "0"),
                    ("parseHeight", None), ("parseHeight", "99.6"))
        self.assertEqual(got, [240, None, None, None, None, 100])

    def test_the_divider_shows_only_when_the_layout_has_stacked(self):
        css = (WEB / "src" / "styles" / "lessons.css").read_text(encoding="utf-8")
        base = re.search(r"\n\.stack-split \{([^}]*)\}", css)
        self.assertIsNotNone(base)
        self.assertIn("display: none", base.group(1))
        stacked = css[css.index("@media (max-width: 900px) {\n  .lessons-wrap {"):]
        stacked = stacked[: stacked.index("\n}\n")]
        self.assertRegex(stacked, r"\.lessons-wrap > \.stack-split \{\s*display: flex;")
        self.assertIn("var(--list-h", stacked)


if __name__ == "__main__":
    unittest.main()
