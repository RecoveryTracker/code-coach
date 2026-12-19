"""Concepts: the screen's pure rules (web/src/lib/concepts.ts), bundled with esbuild and run in node.

Same method as tests/test_quests_ui.py; the expected answers are written by hand here.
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
import * as m from "./concepts.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
let seed = 7;
const rng = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
process.stdout.write(JSON.stringify(calls.map((c) =>
  (c.fn === "shuffled" ? m.shuffled(c.args[0], rng) : m[c.fn](...c.args)) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="concepts_ui_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "concepts.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'concepts.mjs'}", "--log-level=error"],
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


def topic(tid="t", group="Memory", n=4):
    return {"id": tid, "group": group, "questions": [{"key": f"{tid}:{i}"} for i in range(n)]}


MARKS = {"seen": ["t:0", "t:1", "t:2"], "had": ["t:0"], "again": ["t:1", "other:9"]}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class ConceptRules(unittest.TestCase):
    def test_grouped_follows_the_heading_order(self):
        ts = [topic("a", "Culture"), topic("b", "Your language"), topic("c", "Culture"), topic("d", "Odd")]
        got = calls(("grouped", ts))[0]
        self.assertEqual([g["group"] for g in got], ["Your language", "Culture", "Odd"])
        self.assertEqual([t["id"] for t in got[1]["topics"]], ["a", "c"])

    def test_dealt(self):
        t = topic()
        got = calls(("dealt", t, MARKS, "all"), ("dealt", t, MARKS, "unseen"), ("dealt", t, MARKS, "again"))
        self.assertEqual(got, [[0, 1, 2, 3], [3], [1]])

    def test_counts(self):
        self.assertEqual(calls(("counts", topic(), MARKS))[0], {"seen": 3, "had": 1, "again": 1, "total": 4})

    def test_apply_mark_matches_the_server_rule(self):
        empty = {"seen": [], "had": [], "again": []}
        got = calls(("applyMark", empty, "k", "seen"), ("applyMark", {"seen": ["k"], "had": [], "again": ["k"]},
                                                         "k", "had"),
                    ("applyMark", {"seen": ["k"], "had": ["k"], "again": []}, "k", "again"),
                    ("applyMark", {"seen": ["k"], "had": ["k"], "again": []}, "k", "seen"))
        self.assertEqual(got, [
            {"seen": ["k"], "had": [], "again": []},
            {"seen": ["k"], "had": ["k"], "again": []},
            {"seen": ["k"], "had": [], "again": ["k"]},
            {"seen": ["k"], "had": ["k"], "again": []},
        ])

    def test_shuffled_keeps_every_item_and_leaves_the_input(self):
        items = list(range(10))
        got = calls(("shuffled", items))[0]
        self.assertEqual(sorted(got), items)
        self.assertNotEqual(got, items)

    def test_keys(self):
        got = calls(("cardKey", " ", False), ("cardKey", "Enter", False), ("cardKey", "k", False),
                    ("cardKey", "k", True), ("cardKey", "Y", True), ("cardKey", "j", True), ("cardKey", "n", True),
                    ("cardKey", "Enter", True), ("cardKey", "ArrowRight", True), ("cardKey", "ArrowLeft", False),
                    ("cardKey", " ", False, {"typing": True}), ("cardKey", "k", True, {"modifier": True}))
        self.assertEqual(got, ["reveal", "reveal", None, "had", "had", "again", "again", "next", "next", "back",
                               None, None])

    def test_position_line(self):
        got = calls(("positionLine", 2, 12, "all"), ("positionLine", 0, 3, "unseen"), ("positionLine", 0, 1, "again"),
                    ("positionLine", 0, 0, "again"), ("positionLine", 0, 0, "unseen"))
        self.assertEqual(got, ["Question 3 of 12", "Question 1 of 3 not seen yet", "Question 1 of 1 marked Not yet",
                               "Nothing marked Not yet here", "You have seen every question here"])


if __name__ == "__main__":
    unittest.main()
