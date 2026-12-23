"""Quests: the quest log's pure rules (web/src/lib/quests.ts), bundled with esbuild and run in node.

Same method as tests/test_weblab_ui.py; the expected answers are written by hand here.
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
import * as m from "./quests.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="quests_ui_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "quests.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'quests.mjs'}", "--log-level=error"],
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


def obj(key, done=False, language="", language_name="", kind="workbook", kind_name="Workbook", name="x", id=None):
    return {"key": key, "kind": kind, "kind_name": kind_name, "id": key if id is None else id, "language": language,
            "language_name": language_name, "name": name, "mode": kind, "done": done}


def quest(qid="q", chapters=((0, 2), (0, 3)), current=0, next_key="0.0"):
    chs = []
    for ci, (done, total) in enumerate(chapters):
        chs.append({"name": f"C{ci}", "blurb": "b", "done": done, "total": total,
                    "objectives": [obj(f"{ci}.{oi}", oi < done, name=f"o{ci}{oi}") for oi in range(total)]})
    return {"id": qid, "title": qid, "goal": "g", "blurb": "b", "after": "", "chapters": chs,
            "done": sum(d for d, _ in chapters), "total": sum(t for _, t in chapters),
            "current_chapter": current, "next": next_key}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class QuestRules(unittest.TestCase):
    def test_the_players_own_order(self):
        qs = [{"id": i} for i in ("a", "b", "c", "d")]
        ids = lambda got: [q["id"] for q in got]  # noqa: E731
        got = calls(("orderQuests", qs, None), ("orderQuests", qs, ["c", "a"]),
                    ("orderQuests", qs, ["c", "gone", "c", "d", "b", "a"]), ("orderQuests", [], ["a"]))
        self.assertEqual(ids(got[0]), ["a", "b", "c", "d"])            # nothing saved: the server's order
        self.assertEqual(ids(got[1]), ["c", "a", "b", "d"])            # placed ones first, new ones after
        self.assertEqual(ids(got[2]), ["c", "d", "b", "a"])            # a gone id and a repeat are skipped
        self.assertEqual(got[3], [])
        moved = calls(("moveQuest", ["a", "b", "c", "d"], 3, 0), ("moveQuest", ["a", "b", "c", "d"], 0, 2),
                      ("moveQuest", ["a", "b", "c", "d"], 1, 99), ("moveQuest", ["a", "b"], 5, 0),
                      ("moveQuest", ["a", "b", "c"], 2, -4))
        self.assertEqual(moved, [["d", "a", "b", "c"], ["b", "c", "a", "d"], ["a", "c", "d", "b"], ["a", "b"],
                                 ["c", "a", "b"]])
        self.assertEqual(calls(("isCustomOrder", ["a", "b"], ["a", "b"]), ("isCustomOrder", ["b", "a"], ["a", "b"])),
                         [False, True])

    def test_dragging_near_an_edge_scrolls_faster_the_closer_and_the_longer(self):
        # A 600 px area: the zone is 90 px, the hard edge 12 px. Speeds worked out by hand from the rule:
        # 3 px a frame entering the zone, 3 + 42 t^2 inside it, 45 at the edge, up to 3x after 1.5 s held there.
        got = calls(("edgeScrollStep", 300, 0, 600), ("edgeScrollStep", 90, 0, 600), ("edgeScrollStep", 89, 0, 600),
                    ("edgeScrollStep", 51, 0, 600), ("edgeScrollStep", 13, 0, 600), ("edgeScrollStep", 12, 0, 600),
                    ("edgeScrollStep", 5, 0, 600, 750), ("edgeScrollStep", 5, 0, 600, 1500),
                    ("edgeScrollStep", 5, 0, 600, 9000), ("edgeScrollStep", -40, 0, 600),
                    ("edgeScrollStep", 595, 0, 600), ("edgeScrollStep", 700, 0, 600, 1500),
                    ("edgeScrollStep", 549, 0, 600))
        self.assertEqual(got, [0, 0, -3, -14, -44, -45, -90, -135, -135, -45, 45, 135, 14])
        # A short area keeps a third of its height as the zone; an empty one never scrolls.
        self.assertEqual(calls(("edgeScrollStep", 30, 0, 60), ("edgeScrollStep", 55, 0, 60),
                               ("edgeScrollStep", 5, 100, 100)), [0, 45, 0])

    def test_numbers(self):
        got = calls(("percent", 0, 0), ("percent", 1, 3), ("percent", 120, 120),
                    ("countLine", 3, 46), ("countLine", 46, 46), ("countLine", 0, 0))
        self.assertEqual(got, [0, 33, 100, "3 of 46", "Complete", "0 of 0"])

    def test_objective_at_and_pick(self):
        q = quest(chapters=((2, 2), (1, 3)), current=1, next_key="1.1")
        got = calls(("objectiveAt", q, "1.1"), ("objectiveAt", q, "0.0"), ("objectiveAt", q, None),
                    ("objectiveAt", q, "5.0"), ("objectiveAt", q, "1.9"))
        self.assertEqual(got[0]["name"], "o11")
        self.assertEqual(got[1]["name"], "o00")
        self.assertEqual(got[2:], [None, None, None])
        a, b = quest("a"), quest("b")
        self.assertEqual(calls(("pickQuest", [a, b], "b"), ("pickQuest", [a, b], "gone"), ("pickQuest", [a, b], None),
                               ("pickQuest", [], "a")), ["b", "a", "a", None])

    def test_chapter_state(self):
        q = quest(chapters=((2, 2), (1, 3), (0, 4)), current=1, next_key="1.1")
        self.assertEqual(calls(("chapterState", q, 0), ("chapterState", q, 1), ("chapterState", q, 2)),
                         ["done", "current", "later"])
        # A later chapter finished out of order is shown done, even before the current one is.
        q2 = quest(chapters=((1, 2), (3, 3)), current=0, next_key="0.1")
        self.assertEqual(calls(("chapterState", q2, 0), ("chapterState", q2, 1)), ["current", "done"])

    def test_go_says_when_it_switches_language(self):
        js = obj("0.0", language="javascript", language_name="JavaScript")
        lab = obj("0.1", kind="weblab", kind_name="Web Lab")
        got = calls(("goLabel", js, "python"), ("goLabel", js, "javascript"), ("goLabel", lab, "python"),
                    ("whereLine", js), ("whereLine", lab))
        self.assertEqual(got, ["Go (switches to JavaScript)", "Go", "Go", "Workbook · JavaScript", "Web Lab"])

    def test_three_checks(self):
        # By hand: earned marks first; thirds rounded up, the same rule as the server's quests.thresholds.
        got = calls(("checkMarks", 0), ("checkMarks", 2), ("checkMarks", 3),
                    ("thresholds", 20), ("thresholds", 10), ("thresholds", 2), ("thresholds", 1), ("thresholds", 0))
        self.assertEqual(got, [[False, False, False], [True, True, False], [True, True, True],
                               [7, 14, 20], [4, 7, 10], [1, 2, 2], [1, 1, 1], []])

    def test_checks_line_says_when_the_next_check_comes(self):
        page = {**obj("0.0"), "checks": 1, "solved": 9, "of": 20}
        full = {**obj("0.1"), "checks": 3, "solved": 20, "of": 20}
        quiz = {**obj("0.2", kind="predict", kind_name="Predict"), "checks": 2}
        got = calls(("checksLine", page), ("checksLine", full), ("checksLine", quiz))
        self.assertEqual(got, ["1 of 3 checks - 9 of 20 exercises solved, next check at 14",
                               "3 of 3 checks - 20 of 20 exercises solved", "2 of 3 checks"])

    def test_checks_at(self):
        # By hand, a 20-exercise page checks at 7, 14 and 20.
        got = calls(("checksAt", 6, 20), ("checksAt", 7, 20), ("checksAt", 19, 20), ("checksAt", 20, 20))
        self.assertEqual(got, [0, 1, 2, 3])

    def test_checks_earned_names_every_objective_that_went_up(self):
        def wb(checks, solved, lang="python"):
            return {**obj("0.0", kind="workbook", kind_name="Workbook", id="printing", language=lang,
                          language_name="Python", name="Printing"), "checks": checks, "solved": solved, "of": 20}
        def brain(checks):
            return {**obj("0.1", kind="brain", kind_name="Brain Drills", id="eval", language="python",
                          language_name="Python", name="Eval"), "checks": checks}
        def lab(checks, oid="robots"):
            return {**obj("0.2", kind="weblab", kind_name="Web Lab", id=oid, name="Robots"), "checks": checks}
        def log(*quests):
            return {"language": "python", "quests": [
                {"id": f"q{i}", "title": title, "chapters": [{"objectives": list(objs)}]}
                for i, (title, objs) in enumerate(quests)]}
        before = log(("Python basics", [wb(1, 13), brain(0), lab(0)]), ("Again", [wb(1, 13)]))
        after = log(("Python basics", [wb(2, 14), brain(1), lab(3), lab(3, "new-one")]), ("Again", [wb(2, 14)]))
        got = calls(("checksEarned", before, after), ("checksEarned", after, after),
                    ("checksEarned", log(("P", [brain(1)])), log(("P", [brain(3)]))),
                    ("checksEarned", log(("P", [wb(2, 14)])), log(("P", [wb(3, 20)]))))
        self.assertEqual(got[0], [
            {"key": "workbook:python:printing", "checks": 2, "title": "Check 2 of 3 earned",
             "what": "Printing · Workbook · Python", "detail": "Python basics - 14 of 20 solved, next check at 20"},
            {"key": "brain:python:eval", "checks": 1, "title": "Check 1 of 3 earned",
             "what": "Eval · Brain Drills · Python", "detail": "Python basics"},
            {"key": "weblab::robots", "checks": 3, "title": "All 3 checks earned",
             "what": "Robots · Web Lab", "detail": "Python basics"},
        ])
        self.assertEqual(got[1], [])
        self.assertEqual(got[2][0]["title"], "All 3 checks earned")
        self.assertEqual(got[3][0]["detail"], "P - 20 of 20 solved")

    def test_the_marks_you_chase(self):
        got = calls(("toGoLine", 0, 20), ("toGoLine", 6, 20), ("toGoLine", 7, 20), ("toGoLine", 19, 20),
                    ("toGoLine", 20, 20), ("toGoLine", 1, 12))
        self.assertEqual(got, ["7 more to your next check", "1 more to your next check", "7 more to your next check",
                               "1 more to your next check", "All 3 checks earned", "3 more to your next check"])
        got = calls(("chaseLine", 0), ("chaseLine", 3), ("chaseLine", 9), ("chaseLine", 0, "brain"),
                    ("chaseLine", 2, "brain"))
        self.assertEqual(got[0], "0 of 3 checks. Get it right once more for the next.")
        self.assertEqual(got[1:3], ["All 3 checks earned"] * 2)
        self.assertIn("fix the ones you missed", got[3])
        self.assertIn("no misses on the first try", got[4])
        # Only the first three passes earn one; a bonus pass, or none, earns nothing.
        self.assertEqual(calls(("checksGained", 0, 1), ("checksGained", 2, 3), ("checksGained", 3, 4),
                               ("checksGained", 1, 1)), [True, True, False, False])
        self.assertEqual(calls(("earnedTitle", 0, 1), ("earnedTitle", 0, 2), ("earnedTitle", 2, 3)),
                         ["Check 1 of 3 earned", "Checks 1-2 of 3 earned", "All 3 checks earned"])
        # Only the marks earned are on, however many times it was done.
        self.assertEqual(calls(("checkMarks", 1), ("checkMarks", 9)), [[True, False, False], [True] * 3])

    def test_last_line(self):
        got = calls(("lastLine", "2026-12-16", "2026-12-16"), ("lastLine", "2026-12-15", "2026-12-16"),
                    ("lastLine", "2026-12-01", "2026-12-16"), ("lastLine", "2026-10-01", "2026-12-16"),
                    ("lastLine", "", "2026-12-16"), ("lastLine", None, "2026-12-16"))
        self.assertEqual(got, ["today", "yesterday", "15 days ago", "2026-10-01", "", ""])


if __name__ == "__main__":
    unittest.main()
