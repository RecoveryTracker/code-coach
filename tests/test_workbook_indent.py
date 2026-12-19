"""Workbook: Backspace in a line's leading spaces takes back a whole indent.

web/src/lib/workbookIndent.ts (pure) is bundled with the esbuild in web/node_modules and run in node. The expected
texts are written out by hand below: four spaces is one indent, so Backspace in leading spaces goes back to the previous multiple of four, and after code
it takes back up to four spaces (what one Tab put in).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import pytest
from tests.esbuild_cmd import esbuild_argv

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
LIB = WEB / "src" / "lib"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

needs_node = pytest.mark.skipif(
    NODE is None or not ESBUILD.exists(),
    reason="needs node and web/node_modules/esbuild (run npm install in web/)",
)

# (name, text, selection start, selection end) -> what backspaceIndent returns
CASES = [
    ("one indent", "if x:\n    ", 10, 10),
    ("two indents", "if x:\n        ", 14, 14),
    ("six spaces", "      ", 6, 6),
    ("three spaces", "   ", 3, 3),
    ("one space", " ", 1, 1),
    ("text before caret", "if x:\n    print", 15, 15),
    ("tab after code", 'console.log("Code Coach");    ', 30, 30),
    ("two tabs after code", "print(1)        ", 16, 16),
    ("one space after code", "a = 1 ", 6, 6),
    ("three spaces after code", "x   ", 4, 4),
    ("caret mid-indent before text", "    print(1)", 4, 4),
    ("selection", "        ", 2, 8),
    ("start of text", "    ", 0, 0),
    ("empty line", "a\n", 2, 2),
]

EXPECTED = {
    "one indent": {"text": "if x:\n", "caret": 6},
    "two indents": {"text": "if x:\n    ", "caret": 10},
    "six spaces": {"text": "    ", "caret": 4},
    "three spaces": {"text": "", "caret": 0},
    "one space": None,  # an ordinary one-character delete does it
    "text before caret": None,
    "tab after code": {"text": 'console.log("Code Coach");', "caret": 26},
    "two tabs after code": {"text": "print(1)    ", "caret": 12},
    "one space after code": None,
    "three spaces after code": {"text": "x", "caret": 1},
    "caret mid-indent before text": {"text": "print(1)", "caret": 0},
    "selection": None,
    "start of text": None,
    "empty line": None,
}


def results() -> dict:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        built = subprocess.run(
            [*esbuild_argv(NODE, ESBUILD), str(LIB / "workbookIndent.ts"), "--bundle", "--format=esm", "--platform=node",
             f"--outfile={tmp / 'indent.mjs'}"],
            capture_output=True, text=True, encoding="utf-8", timeout=60,
        )
        assert built.returncode == 0, built.stderr
        harness = (
            'import { backspaceIndent } from "./indent.mjs";\n'
            f"const cases = {json.dumps(CASES)};\n"
            "const out = {};\n"
            "for (const [name, text, a, b] of cases) out[name] = backspaceIndent(text, a, b, 4);\n"
            "console.log(JSON.stringify(out));\n"
        )
        (tmp / "harness.mjs").write_text(harness, encoding="utf-8")
        ran = subprocess.run([NODE, str(tmp / "harness.mjs")], capture_output=True, text=True, encoding="utf-8",
                             timeout=60)
        assert ran.returncode == 0, ran.stderr
        return json.loads(ran.stdout)


@needs_node
class BackspaceIndentTests(unittest.TestCase):
    def test_backspace_takes_back_a_whole_indent(self):
        got = results()
        for name, want in EXPECTED.items():
            with self.subTest(name):
                self.assertEqual(got[name], want)
