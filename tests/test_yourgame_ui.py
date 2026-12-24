"""Your game: the screen's pure rules (web/src/lib/yourgame.ts, gamePage.ts), bundled with esbuild and run in node.

Same method as tests/test_breakit_ui.py; the expected answers are written by hand here.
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
import * as a from "./yourgame.mjs";
import * as b from "./gamePage.mjs";
import { readFileSync } from "node:fs";
const { fn, args } = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify({ ...a, ...b }[fn](...args) ?? null));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="yourgame_ui_test_"))
    unittest.addModuleCleanup(shutil.rmtree, tmp, ignore_errors=True)
    for name in ("yourgame", "gamePage"):
        built = subprocess.run(
            [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / f"{name}.ts"), "--bundle", "--format=esm",
             "--platform=node", f"--outfile={tmp / f'{name}.mjs'}", "--log-level=error"],
            capture_output=True, text=True, timeout=120,
        )
        assert built.returncode == 0, built.stderr
    (tmp / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    return tmp


def call(fn, *args):
    tmp = _bundle_dir()
    path = tmp / "call.json"
    path.write_text(json.dumps({"fn": fn, "args": list(args)}), encoding="utf-8")
    ran = subprocess.run([NODE, str(tmp / "harness.mjs"), str(path)], capture_output=True, text=True,
                         encoding="utf-8", timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)


def card(id="a", hint="", edits=()):
    return {"id": id, "hint": hint, "edits": list(edits)}


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class YourGameRules(unittest.TestCase):
    def test_growth(self):
        self.assertEqual(call("growthLine", {"mods": [], "to_next": 2}), "No mods yet. 2 more and it grows.")
        self.assertEqual(call("growthLine", {"mods": [1], "to_next": 1}), "1 mod. 1 more and it grows.")
        self.assertEqual(call("growthLine", {"mods": [1] * 11, "to_next": 0}),
                         "11 mods. Fully grown, and still yours to change.")

    def test_a_finished_mod_says_when_the_game_grew(self):
        self.assertEqual(call("doneLine", "Zigzag", "Playable", {"stage": "Playable"}), "Zigzag is in your game.")
        self.assertEqual(call("doneLine", "Zigzag", "Playable", {"stage": "Packed"}),
                         "Zigzag is in, and your game grew: it's Packed now.")

    def test_help_goes_hint_then_one_way_then_nothing(self):
        self.assertEqual(call("helpLabel", card()), "Hint")
        self.assertEqual(call("helpLabel", card(hint="x")), "Show me one way")
        self.assertEqual(call("helpLabel", card(hint="x", edits=[{}])), "")

    def test_the_chosen_card_stays_only_while_it_is_in_the_hand(self):
        self.assertEqual(call("keepChosen", [card("a"), card("b")], "b"), "b")
        self.assertEqual(call("keepChosen", [card("a")], "b"), "")

    def test_a_refusal_is_a_sentence(self):
        self.assertEqual(call("errorWords", '{"detail":"Pick a starter first."}'), "Pick a starter first.")
        self.assertEqual(call("errorWords", "Failed to fetch"), "Failed to fetch")
        self.assertEqual(call("errorWords", "null"), "null")

    def test_levels(self):
        self.assertEqual([call("levelDots", n) for n in (1, 3)], ["●○○", "●●●"])

    def test_the_preview_knows_where_your_code_starts(self):
        page = call("previewPage", "H1\nH2", "first();\nsecond();", "")
        start = int(page.split("boot('play', ")[1].split(")")[0])
        self.assertEqual(page.split("\n")[start - 1], "first();")
        self.assertIn(".focus()", page)
        self.assertNotIn(".focus()", call("previewPage", "H", "x", "", False))

    def test_the_kept_file_is_a_whole_page_and_cannot_be_broken_out_of(self):
        page = call("gameFile", "Me & <b>", "const s = '</script>';")
        self.assertIn("<title>Me &amp; &lt;b></title>", page)
        self.assertEqual(page.count("</script>"), 1)
        self.assertIn('<canvas width="480" height="320">', page)
        self.assertEqual(call("fileName", "  Gold Rush 2! "), "gold-rush-2.html")
        self.assertEqual(call("fileName", "!!"), "my-game.html")


if __name__ == "__main__":
    unittest.main()
