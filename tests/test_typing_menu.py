"""The typing trainer's one Drill menu (web/src/lib/typingMenu.ts), bundled with esbuild and run in node,
and the server's deal surviving a restart (code_coach/typing/drills.py).

Same method as tests/test_concepts_ui.py; the expected answers are written by hand here.
"""

from __future__ import annotations

import atexit
import functools
import json
import random
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HARNESS = """
import * as m from "./menu.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args) ?? null)));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="typing_menu_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [NODE, str(ESBUILD), str(WEB / "src" / "lib" / "typingMenu.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'menu.mjs'}", "--log-level=error"],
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


def call(fn, *args):
    return calls((fn, *args))[0]


THEMES = [
    {"id": "pycode", "has_blocks": True}, {"id": "pyalgo", "has_blocks": True},
    {"id": "jscode", "has_blocks": True}, {"id": "gocode", "has_blocks": False},
    {"id": "vocab", "has_blocks": False},
]


def modes(*ids):
    return [{"id": i} for i in ids]


SECTIONS = [
    {"id": "everything", "name": "All", "modes": modes("random", "whack", "common")},
    {"id": "home", "name": "Home Row", "modes": modes("random", "whack", "drill", "words")},
    {"id": "top", "name": "Top Row", "modes": modes("whack", "drill")},
    {"id": "letters", "name": "All Letters", "modes": modes("random", "common", "timed", "words")},
    {"id": "code", "name": "Code", "modes": modes("random", "whack", "blocks", "reps", "teach", "speed")},
]


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and the web packages")
class MenuRules(unittest.TestCase):
    def test_code_follows_the_app_language(self):
        self.assertEqual(call("codeLanguage", "javascript", THEMES), "javascript")
        self.assertEqual(call("codeLanguage", "python", THEMES), "python")
        # The farm's language is Python's syntax.
        self.assertEqual(call("codeLanguage", "tfwr", THEMES), "python")
        # A language with no code themes at all falls back to Python.
        self.assertEqual(call("codeLanguage", "zig", THEMES), "python")
        # A language not in the table finds "<id>code".
        self.assertEqual(call("codeLanguage", "go", THEMES), "go")

    def test_code_theme_is_the_languages_code_blended(self):
        self.assertEqual(call("codeTheme", "python", "random", THEMES), "pycode,pyalgo")
        self.assertEqual(call("codeTheme", "javascript", "speed", THEMES), "jscode")
        self.assertEqual(call("codeTheme", "python", "teach", THEMES), "python")
        # Whole functions need themes that have them: Go's has none.
        self.assertEqual(call("codeTheme", "go", "blocks", THEMES), "")
        self.assertEqual(call("codeTheme", "go", "random", THEMES), "gocode")

    def test_the_menu_has_code_first_and_the_rows_last(self):
        got = call("menuChoices", SECTIONS, THEMES, "python", ["python"])
        ids = [c["id"] for c in got]
        self.assertEqual(ids[0], "code:random")
        self.assertEqual(got[0]["label"], "Code")
        self.assertEqual(
            ids,
            ["code:random", "code:blocks", "code:reps", "code:speed", "code:teach",
             "words:common", "words:timed", "words:words",
             "keys:home", "keys:top", "keys:letters", "keys:everything"],
        )
        self.assertEqual({c["group"] for c in got if c["id"].startswith("keys:")}, {"Keyboard basics"})

    def test_code_entries_a_language_cannot_fill_are_left_out(self):
        ids = [c["id"] for c in call("menuChoices", SECTIONS, THEMES, "go", ["python"])]
        self.assertIn("code:random", ids)
        self.assertNotIn("code:blocks", ids)
        self.assertNotIn("code:reps", ids)
        self.assertNotIn("code:teach", ids)

    def test_a_section_and_mode_show_as_one_entry(self):
        self.assertEqual(call("choiceIdFor", "code", "random"), "code:random")
        self.assertEqual(call("choiceIdFor", "letters", "timed"), "words:timed")
        self.assertEqual(call("choiceIdFor", "letters", "whack"), "keys:letters")
        self.assertEqual(call("choiceIdFor", "home", "drill"), "keys:home")
        # Key games on the code section read as Code symbols.
        self.assertEqual(call("choiceIdFor", "code", "whack"), "keys:coding")

    def test_key_styles_leave_out_code_and_english_drills(self):
        self.assertEqual(call("keyStyles", SECTIONS[0]), ["random", "whack"])
        self.assertEqual(call("keyStyles", SECTIONS[4]), ["random", "whack", "speed"])
        self.assertEqual(call("keyStyles", None), [])

    def test_landing_keeps_the_style_when_it_can(self):
        home = {"id": "keys:home", "label": "Home row", "group": "Keyboard basics", "section": "home", "mode": ""}
        top = {"id": "keys:top", "label": "Top row", "group": "Keyboard basics", "section": "top", "mode": ""}
        self.assertEqual(call("landing", home, SECTIONS, "drill"), {"section": "home", "mode": "drill"})
        self.assertEqual(call("landing", home, SECTIONS, "blocks"), {"section": "home", "mode": "random"})
        # Top row has no "random": its first style.
        self.assertEqual(call("landing", top, SECTIONS, "blocks"), {"section": "top", "mode": "whack"})
        code = {"id": "code:reps", "label": "x", "group": "Code", "section": "code", "mode": "reps"}
        self.assertEqual(call("landing", code, SECTIONS, "drill"), {"section": "code", "mode": "reps"})

    def test_only_code_drills_follow_the_language(self):
        self.assertTrue(call("followsLanguage", "code", "random"))
        self.assertTrue(call("followsLanguage", "code", "blocks"))
        self.assertFalse(call("followsLanguage", "code", "whack"))
        self.assertFalse(call("followsLanguage", "letters", "random"))


class DealSurvivesARestart(unittest.TestCase):
    """The deal is on disk, so a server restart does not start it over."""

    def setUp(self):
        from code_coach.typing import drills

        self.drills = drills
        drills.reset_deals()
        self.addCleanup(drills.reset_deals)

    def _forget_memory(self):
        # What a restart does: the module's memory is gone, the file is not.
        self.drills._dealt.clear()
        self.drills._deals_loaded_from = None

    def test_no_line_comes_back_until_the_pool_is_used_up(self):
        from code_coach.typing.drills import Passage

        pool = tuple(Passage(f"line {i}", "t") for i in range(12))
        seen: list[str] = []
        for round_ in range(4):
            self._forget_memory()
            seen += [p.text for p in self.drills._deal("k", pool, random.Random(round_), 3)]
        self.assertEqual(len(seen), 12)
        self.assertEqual(len(set(seen)), 12)

    def test_without_the_file_the_deal_starts_over(self):
        from code_coach.typing.drills import Passage

        pool = tuple(Passage(f"line {i}", "t") for i in range(4))
        first = {p.text for p in self.drills._deal("k", pool, random.Random(1), 3)}
        self.drills._deals_path().unlink()
        self._forget_memory()
        second = {p.text for p in self.drills._deal("k", pool, random.Random(1), 3)}
        # Same seed and a fresh deal: the same three lines again.
        self.assertEqual(first, second)

    def test_the_file_lives_beside_the_progress_file_and_holds_no_text(self):
        from code_coach.progress.store import active_store
        from code_coach.typing.drills import Passage

        self.drills._deal("k", (Passage("print('secret words')", "t"),), random.Random(0), 1)
        path = self.drills._deals_path()
        self.assertEqual(path.parent, active_store().path.parent)
        self.assertNotIn(".code_coach", str(path))
        body = path.read_text(encoding="utf-8")
        self.assertNotIn("secret", body)


if __name__ == "__main__":
    unittest.main()
