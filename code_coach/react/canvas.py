"""React for the Canvas React track: the learner's App.jsx, bundled for a page the browser runs.

A React step is a page step (`Step.kind == "dom"`, see canvas/dom.py): the same preview frame, the same hidden check
frame, the same harness. What differs is the code. The browser cannot run JSX or `import ... from "react"`, so the
server bundles App.jsx with React (esbuild, from web/node_modules) into one script, and that script is what the
harness injects. The script mounts App's default export on `#root`.

In a check (the harness sets `window.__ccMode = "check"`) the mount and every click, keypress and keystroke the check
makes go through React's `act`, so the page has finished updating - effects included - before the check reads it. In
the preview it mounts the ordinary way, and real clicks update the page as they would in any React app.

Errors name App.jsx lines: the bundle's source map is turned into `lines` ({bundle line: [[column, App.jsx line]]}),
and the harness reads a stack frame's line and column through it. A build error (a typo, no default export) comes back as `error`
with its line, and the harness reports it as it reports any mistake.
"""

from __future__ import annotations

import functools
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from code_coach.react.runner import ESBUILD, WEB, _decode

ENTRY = """import * as __app from "./App.jsx";
import { act as __act, createElement as __h } from "react";
import { createRoot as __createRoot } from "react-dom/client";
(() => {
  const App = __app.default;
  if (typeof App !== "function") {
    throw new Error("App.jsx has no export default function: write export default function App() { ... }");
  }
  const where = document.getElementById("root");
  if (!where) throw new Error("the page has no element with id=\\"root\\" to put App in");
  const root = __createRoot(where);
  if (window.__ccMode === "check") {
    globalThis.IS_REACT_ACT_ENVIRONMENT = true;
    window.__ccAct = __act;
    __act(() => root.render(__h(App)));
  } else {
    root.render(__h(App));
  }
})();
"""


def _friendly(message: str) -> tuple[str, int]:
    """esbuild's first error, as (message, App.jsx line or 0)."""
    where = re.search(r"App\.jsx:(\d+):\d+", message)
    what = re.search(r"ERROR\]\s*([^\n]*)", message) or re.search(r"error:\s*([^\n]*)", message)
    text = what.group(1).strip() if what else (message.strip().splitlines() or ["the code could not be built"])[0]
    if "No matching export" in text and "default" in text:
        text = "App.jsx has no export default: write export default function App() { ... }"
    return text, int(where.group(1)) if where else 0


@functools.lru_cache(maxsize=64)
def bundle(code: str) -> dict:
    """{"js": the script, "lines": {bundle line: [[column, App.jsx line or 0], ...]}, "error": None} - or, when it
    does not build,
    {"js": "", "lines": {}, "error": {"message": ..., "line": ...}}."""
    work = Path(tempfile.mkdtemp(prefix="cc-react-canvas-"))
    try:
        (work / "App.jsx").write_text(code, encoding="utf-8")
        (work / "entry.jsx").write_text(ENTRY, encoding="utf-8")
        env = {**os.environ, "NODE_PATH": str(WEB / "node_modules")}
        done = subprocess.run(
            [str(ESBUILD), "entry.jsx", "--bundle", "--format=iife", "--jsx=automatic",
             "--define:process.env.NODE_ENV=\"development\"", "--log-level=error", "--color=false",
             "--sourcemap=external", "--outfile=out.js"],
            cwd=work, env=env, capture_output=True, text=True, timeout=120,
        )
        if done.returncode != 0:
            message, line = _friendly(done.stderr or done.stdout)
            return {"js": "", "lines": {}, "error": {"message": message, "line": line}}
        js = (work / "out.js").read_text(encoding="utf-8")
        smap = json.loads((work / "out.js.map").read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    app = next((i for i, s in enumerate(smap.get("sources", [])) if s.endswith("App.jsx")), None)
    lines: dict[str, list[list[int]]] = {}
    if app is not None:
        for number, row in enumerate(_decode(smap), start=1):
            # Where each stretch of this bundle line came from: [first column (1-based, as a stack prints it),
            # App.jsx line, or 0 for React's own code]. JSX puts several elements on one bundle line.
            spans = [[col + 1, sline + 1 if src == app else 0] for col, src, sline in row]
            if any(line for _, line in spans):
                lines[str(number)] = spans
    return {"js": js.replace("</script", "<\\/script"), "lines": lines, "error": None}
