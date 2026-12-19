"""Web Lab: the screen's pure rules (web/src/lib/weblab.ts), bundled with esbuild and run in node.

Same method as tests/test_magnets_ui.py; the expected answers are written by hand here.
"""

from __future__ import annotations

import functools
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from code_coach.weblab.challenges import CHALLENGES, SKILLS
from tests.esbuild_cmd import esbuild_argv

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HARNESS = """
import * as m from "./weblab.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args))));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="weblab_ui_test_"))
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "weblab.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'weblab.mjs'}", "--log-level=error"],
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


def ch(id, skill, solved=False):
    return {"id": id, "skill": skill, "solved": solved}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class WebLabRules(unittest.TestCase):
    def test_rules(self):
        skills = [{"id": "recon", "name": "R"}, {"id": "js", "name": "J"}, {"id": "sql", "name": "S"}]
        got = calls(
            ("groupBySkill", skills, [ch("a", "sql"), ch("b", "recon"), ch("c", "sql")]),
            ("progressLine", 0, 14), ("progressLine", 3, 14), ("progressLine", 14, 14),
            ("nextUp", [ch("a", "x", True), ch("b", "x"), ch("c", "x")]), ("nextUp", [ch("a", "x", True)]),
            ("startUrl", "http://127.0.0.1:8780/", "/robots.txt"), ("startUrl", "http://127.0.0.1:8780", "admin"),
            ("hintButton", 0, 3), ("hintButton", 2, 3), ("hintButton", 3, 3),
            ("cleanFlag", "backup_key = FLAG{0123456789abcdef}\n"), ("cleanFlag", "  flag{ab} "),
            ("cleanFlag", " nope "),
            ("levelLabel", 1), ("levelLabel", 3),
        )
        self.assertEqual(got[0], [
            {"id": "recon", "name": "R", "challenges": [ch("b", "recon")]},
            {"id": "sql", "name": "S", "challenges": [ch("a", "sql"), ch("c", "sql")]},
        ])
        self.assertEqual(got[1:4], ["14 flags to find", "3 of 14 flags found", "All 14 flags found"])
        self.assertEqual(got[4:6], ["b", None])
        self.assertEqual(got[6:8], ["http://127.0.0.1:8780/robots.txt", "http://127.0.0.1:8780/admin"])
        self.assertEqual(got[8:11], ["Show a hint (1 of 3)", "Another hint (3 of 3)", None])
        self.assertEqual(got[11:14], ["FLAG{0123456789abcdef}", "flag{ab}", "nope"])
        self.assertEqual(got[14:16], ["Look around", "Bend a filter"])

    def test_every_challenge_sits_under_a_heading(self):
        skills = [{"id": k, "name": v} for k, v in SKILLS.items()]
        challenges = [{"id": c.id, "skill": c.skill, "solved": False} for c in CHALLENGES]
        groups = calls(("groupBySkill", skills, challenges))[0]
        self.assertEqual(sorted(c["id"] for g in groups for c in g["challenges"]), sorted(c.id for c in CHALLENGES))


if __name__ == "__main__":
    unittest.main()
