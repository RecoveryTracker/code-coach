"""Gotchas' "Walk through it": the tracer's new fields and the step-through's pure rules (web/src/lib/gotchaWalk.ts).

Same method as tests/test_magnets_ui.py: bundle the TypeScript with the esbuild already in web/node_modules and run
it in node. The programs are traced for real (code_coach.visualize.trace_code); the expected frames below are worked
out by hand from the programs, then held to what the real tracer and the real rules produce.
"""

from __future__ import annotations

import functools
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from code_coach.visualize import trace_code
from tests.esbuild_cmd import esbuild_argv

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HARNESS = """
import * as m from "./walk.mjs";
import { readFileSync } from "node:fs";
const calls = JSON.parse(readFileSync(process.argv[2], "utf8"));
process.stdout.write(JSON.stringify(calls.map((c) => m[c.fn](...c.args))));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="gotcha_walk_test_"))
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "gotchaWalk.ts"), "--bundle",
         "--format=esm", "--platform=node", f"--outfile={tmp / 'walk.mjs'}", "--log-level=error"],
        capture_output=True, text=True, timeout=120,
    )
    assert built.returncode == 0, built.stderr
    (tmp / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    return tmp


def call(fn: str, *args):
    tmp = _bundle_dir()
    calls = tmp / f"calls-{fn}-{abs(hash(json.dumps(args, sort_keys=True)))}.json"
    calls.write_text(json.dumps([{"fn": fn, "args": list(args)}]), encoding="utf-8")
    ran = subprocess.run([NODE, str(tmp / "harness.mjs"), str(calls)],
                         capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)[0]


def frames_for(code: str, language: str = "python") -> list[dict]:
    result = trace_code(code, language=language)
    assert result["ok"], result
    return call("walkFrames", {**result, "call": ""}, language)


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class RunnerFieldsTests(unittest.TestCase):
    """The Python tracer now says how much was printed by each step, and where the program ended up."""

    def test_out_counts_what_was_printed_before_each_line(self):
        r = trace_code('print("ab")\nprint("c")\nx = 1\n', language="python")
        # Before line 1 nothing; before line 2 "ab\n" (3 chars); before line 3 "ab\nc\n" (5).
        self.assertEqual([(s["line"], s["out"]) for s in r["steps"]], [(1, 0), (2, 3), (3, 5)])

    def test_final_shows_what_the_last_line_did(self):
        r = trace_code("a = [1]\nb = a\nb.append(2)\n", language="python")
        # No line snapshot is taken after line 3, so only `final` has the 2 in it.
        self.assertEqual(r["steps"][-1]["line"], 3)
        final = r["final"]
        self.assertEqual(set(final["vars"]), {"a", "b"})
        ref = final["vars"]["a"]["id"]
        self.assertEqual(final["vars"]["b"]["id"], ref)  # one list, two names
        self.assertEqual([v["v"] for v in final["heap"][str(ref)]["items"]], [1, 2])

    def test_final_leaves_out_functions_and_modules(self):
        r = trace_code("import math\ndef f():\n    return 1\nclass C:\n    pass\nn = f()\n", language="python")
        self.assertEqual(set(r["final"]["vars"]), {"n"})


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules (npm install in web/)")
class WalkFramesTests(unittest.TestCase):
    def test_rebinding_the_loop_variable_leaves_the_list_alone(self):
        # The first card of the whole mode: i doubles every pass, arr never moves.
        f = frames_for("arr = [1, 2, 3]\nfor i in arr:\n    i = i * 2\nprint(arr)\n")
        # Lines: 1, 2, 3, 2, 3, 2, 3, 2, 4, then the end.
        self.assertEqual([x["line"] for x in f], [1, 2, 3, 2, 3, 2, 3, 2, 4, None])
        # After `i = i * 2` runs (the frame for line 2 that follows it), i went 1 -> 2 and arr did not change.
        self.assertEqual(f[3]["changes"], [{"name": "i", "how": "changed", "before": "1", "after": "2"}])
        self.assertEqual({v["name"]: v["text"] for v in f[3]["vars"]}, {"arr": "[1, 2, 3]", "i": "2"})
        end = f[-1]
        self.assertTrue(end["done"])
        self.assertEqual(end["printed"], "[1, 2, 3]\n")
        self.assertEqual({v["name"]: v["text"] for v in end["vars"]}, {"arr": "[1, 2, 3]", "i": "6"})

    def test_two_names_one_list_is_said_out_loud(self):
        f = frames_for("a = [1]\nb = a\nb.append(2)\nb = b + [3]\nprint(a)\n")
        # Before line 3 runs, a and b are the same list.
        self.assertEqual(f[2]["line"], 3)
        self.assertEqual(f[2]["shared"], [{"names": ["a", "b"], "kind": "list"}])
        # `b.append(2)` changed both names' value: the frame for line 4 says so for each.
        self.assertEqual(f[3]["changes"], [
            {"name": "a", "how": "changed", "before": "[1]", "after": "[1, 2]"},
            {"name": "b", "how": "changed", "before": "[1]", "after": "[1, 2]"},
        ])
        # `b = b + [3]` builds a NEW list: from line 5 on they are not shared any more.
        self.assertEqual(f[4]["line"], 5)
        self.assertEqual(f[4]["shared"], [])
        self.assertEqual(f[-1]["printed"], "[1, 2]\n")
        self.assertEqual(call("sharedText", {"names": ["a", "b"], "kind": "list"}),
                         "a and b are the same list: a change made through one shows in both.")

    def test_a_call_is_a_new_scope_not_a_change(self):
        f = frames_for("def f(x=[]):\n    x.append(1)\n    return x\nf()\nprint(f())\n")
        # Lines: 1, 4, then f: 2, 3, return(3); 5, then f again: 2, 3, return(3); end.
        self.assertEqual([(x["line"], x["func"]) for x in f], [
            (1, ""), (4, ""), (2, "f"), (3, "f"), (3, "f"), (5, ""), (2, "f"), (3, "f"), (3, "f"), (None, ""),
        ])
        # Entering f is not "x is new": it is a different scope, so no changes are listed.
        self.assertEqual(f[2]["changes"], [])
        # The second call starts with the list the first call left behind - the trap itself.
        self.assertEqual(f[6]["vars"], [{"name": "x", "text": "[1]", "ref": f[6]["vars"][0]["ref"], "kind": "list"}])
        self.assertEqual(f[8]["returned"], "[1, 1]")
        self.assertEqual(call("frameTitle", f[8], None), "f() hands back [1, 1]")
        self.assertEqual(call("frameTitle", f[2], None), "About to run line 2 (inside f())")
        self.assertEqual(f[-1]["printed"], "[1, 1]\n")

    def test_an_error_ends_the_walk(self):
        r = trace_code("d = {}\nprint(d['k'])\n", language="python")
        f = call("walkFrames", {**r, "call": ""}, "python")
        self.assertEqual(call("frameTitle", f[-1], r["error"]), "Stopped with an error")
        self.assertEqual(call("errorLine", r["error"]), "KeyError: 'k'")

    def test_values_print_the_way_the_language_does(self):
        heap = {"1": {"k": "list", "tuple": True, "n": 1, "items": [{"k": "prim", "t": "none", "v": None}]}}
        self.assertEqual(call("valueText", {"k": "ref", "id": 1}, heap, "python"), "(None,)")
        self.assertEqual(call("valueText", {"k": "prim", "t": "bool", "v": True}, {}, "javascript"), "true")
        self.assertEqual(call("valueText", {"k": "prim", "t": "str", "v": "hi"}, {}, "python"), "'hi'")
        self.assertEqual(call("valueText", {"k": "prim", "t": "str", "v": "hi"}, {}, "javascript"), '"hi"')

    def test_javascript_functions_are_not_listed_as_variables(self):
        f = frames_for("const a = [1, 2];\nconst b = a;\nfunction f(x) {\n  return x.length;\n}\n"
                       "b.push(3);\nconsole.log(f(a));\n", "javascript")
        names = {v["name"] for frame in f for v in frame["vars"]}
        self.assertNotIn("f", names)
        # Node's tracer keeps object identity, so a and b are one array.
        at_push = next(x for x in f if x["line"] == 6)
        self.assertEqual(at_push["shared"], [{"names": ["a", "b"], "kind": "list"}])
        self.assertEqual(f[-1]["printed"].strip(), "3")  # Node's tracer trims the last newline

    def test_change_sentences(self):
        self.assertEqual(call("changeText", {"name": "i", "how": "changed", "before": "1", "after": "2"}), "i: 1 → 2")
        self.assertEqual(call("changeText", {"name": "t", "how": "new", "before": "", "after": "0"}), "t = 0  (new)")
        self.assertEqual(call("canWalk", "python"), True)
        self.assertEqual(call("canWalk", "rust"), False)


if __name__ == "__main__":
    unittest.main()
