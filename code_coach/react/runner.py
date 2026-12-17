"""Run React code in real React 19: esbuild + the React in web/node_modules, mounted in headless Chrome.

Used by the app (a JavaScript program with an `export default` is React: `engine.run_code` sends it here, so the
Workbook, Magnets, Predict and the rest run React pages with no route of their own) and by the tests
(`tests/react_oracle.py`, the oracle for every React answer).

`run(cases)` takes `{key: (code, probe)}` and gives `{key: result}` in ONE Chrome: every module is bundled
together, each default export is mounted with `react-dom/client` inside `act`, then its probe runs. A default export
that is an ELEMENT (`export default <StrictMode><App /></StrictMode>;`) is rendered as the root, the way an app's
main.jsx hands it to createRoot().render(). A result is the probe's string, or `ERROR: ...` (a build error names the
line, a throw is its message). A probe is the body of an async function with
`html() text() click(label) type(label, value) read(selector) logs said() box` in scope (`read` gives an input's
value, else the text; `box` is the container); an empty probe is `return html();`.

`run_program(code)` is what a React PROGRAM prints, by the one rule the Workbook, the slides and the drills share:
every console.log, one call a line; or, when it logs nothing, the HTML it renders. A failure is reported like Node's:
`App.jsx:<line>` when the program's own code threw (found from the stack and esbuild's source map), then
`TypeError: ...` (React's own errors, such as "Too many re-renders", have no line of the program to blame).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if os.name == "nt" else "esbuild")

#: What a React program prints: its logs, one a line; else the HTML it renders.
PROGRAM_PROBE = 'return logs.length ? logs.join("\\n") : html();'


def is_react(code: str) -> bool:
    """A React program: a module with a default export (no plain JavaScript exercise has one)."""
    return bool(re.search(r"^\s*export\s+default\b", code, re.M))


def missing() -> str:
    """Why React code cannot run here, or "" when it can."""
    from code_coach.canvas.dom import find_chrome

    if not ESBUILD.is_file():
        return "esbuild is not in web/node_modules (run npm install in web/)"
    if not (WEB / "node_modules" / "react-dom" / "client.js").is_file():
        return "React is not in web/node_modules (run npm install in web/)"
    if find_chrome() is None:
        return "React runs in Google Chrome or Chromium, and neither is installed"
    return ""


_HELPERS = r"""
import { act, createElement, isValidElement } from "react";
import { createRoot } from "react-dom/client";
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
const realLog = console.log;
function show(v) {
  if (typeof v === "string") return v;
  if (v === undefined) return "undefined";
  if (typeof v === "number" || typeof v === "boolean" || v === null) return String(v);
  try { return JSON.stringify(v); } catch (e) { return String(v); }
}
async function runOne(key, Component, probe) {
  const container = document.createElement("div");
  document.body.append(container);
  const logs = [];
  console.log = (...args) => { logs.push(args.map(show).join(" ")); };
  let root = null;
  let value;
  let stack = "";
  try {
    if (Component === undefined) throw new Error("there is no export default: export the component to show");
    root = createRoot(container);
    const top = isValidElement(Component) ? Component : createElement(Component);
    await act(async () => { root.render(top); });
    const h = {
      logs,
      box: container,
      read: (sel) => {
        const el = container.querySelector(sel);
        if (!el) throw new Error("nothing matches " + sel);
        return el.tagName === "INPUT" ? el.value : el.textContent;
      },
      html: () => container.innerHTML,
      text: () => container.textContent,
      said: () => logs.join(", "),
      click: async (label) => {
        const all = [...container.querySelectorAll("button")];
        const b = all.find((x) => x.textContent === label);
        if (!b) throw new Error("no button labelled " + JSON.stringify(label));
        await act(async () => { b.click(); });
      },
      type: async (label, text) => {
        const box = container.querySelector(`input[aria-label="${label}"]`);
        if (!box) throw new Error("no input labelled " + JSON.stringify(label));
        const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
        await act(async () => {
          set.call(box, text);
          box.dispatchEvent(new Event("input", { bubbles: true }));
        });
      },
    };
    value = String(await probe(h));
  } catch (e) {
    const named = e && e.name ? e.name + ": " : "";
    value = "ERROR: " + named + (e && e.message ? e.message : String(e));
    stack = (e && e.stack) || "";
  } finally {
    console.log = realLog;
    try { if (root) await act(async () => root.unmount()); } catch (e) { /* reported above */ }
    container.remove();
  }
  parent.postMessage({ cc: 1, id: key, value, stack }, "*");
}
"""


def _entry(cases: dict[str, tuple[str, str]], names: dict[str, str]) -> str:
    lines = [_HELPERS]
    for key, name in names.items():
        lines.append(f'import * as M_{name} from "./{name}.jsx";')
    lines.append("const CASES = [")
    for key, name in names.items():
        probe = cases[key][1].strip() or "return html();"
        lines.append(
            f"  [{json.dumps(key)}, M_{name}.default, "
            f"async ({{ html, text, click, type, logs, said, read, box }}) => {{\n{probe}\n}}],"
        )
    lines.append("];")
    lines.append(
        "(async () => {\n"
        "  for (const [key, C, probe] of CASES) await runOne(key, C, probe);\n"
        '  parent.postMessage({ cc: 1, id: "__done__", value: "done" }, "*");\n'
        "})();"
    )
    return "\n".join(lines)


def _bundle(work: Path, cases: dict[str, tuple[str, str]]) -> tuple[str, dict[str, str]]:
    """The bundle, and {key: build error} for cases left out of it."""
    names = {key: f"case{i}" for i, key in enumerate(cases)}
    for key, name in names.items():
        (work / f"{name}.jsx").write_text(cases[key][0], encoding="utf-8")
    env = {**os.environ, "NODE_PATH": str(WEB / "node_modules")}
    bad: dict[str, str] = {}
    while True:
        live = {k: n for k, n in names.items() if k not in bad}
        (work / "entry.jsx").write_text(_entry(cases, live), encoding="utf-8")
        done = subprocess.run(
            [str(ESBUILD), "entry.jsx", "--bundle", "--format=iife", "--jsx=automatic",
             "--define:process.env.NODE_ENV=\"development\"", "--log-level=error", "--color=false",
             "--sourcemap=external", "--outfile=out.js"],
            cwd=work, env=env, capture_output=True, text=True, timeout=120,
        )
        if done.returncode == 0:
            global _LAST_MAP
            _LAST_MAP = json.loads((work / "out.js.map").read_text(encoding="utf-8"))
            return (work / "out.js").read_text(encoding="utf-8"), bad
        message = done.stderr
        hit = next((key for key, name in live.items() if f"{name}.jsx" in message), None)
        if hit is None:
            raise RuntimeError("esbuild failed outside any snippet:\n" + message)
        bad[hit] = "ERROR: does not build: " + _first_error(message, live[hit])


def _first_error(message: str, name: str) -> str:
    """`line 3: Expected ";" but found "x"` from esbuild's report on one file."""
    what = re.search(r"ERROR\]\s*([^\n]*)", message) or re.search(r"error:\s*([^\n]*)", message)
    where = re.search(rf"{re.escape(name)}\.jsx:(\d+):\d+", message)
    text = what.group(1).strip() if what else message.strip().splitlines()[0]
    return f"line {where.group(1)}: {text}" if where else text


_LAST_MAP: dict = {}

_B64 = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")}


def _vlq(segment: str) -> list[int]:
    out, value, shift = [], 0, 0
    for ch in segment:
        digit = _B64[ch]
        value += (digit & 31) << shift
        if digit & 32:
            shift += 5
        else:
            out.append(-(value >> 1) if value & 1 else value >> 1)
            value, shift = 0, 0
    return out


def _decode(smap: dict) -> list[list[tuple[int, int, int]]]:
    """Per generated line: (generated column, source index, source line 0-based), from a source map's mappings."""
    lines: list[list[tuple[int, int, int]]] = []
    src = sline = 0
    for text in smap.get("mappings", "").split(";"):
        col = 0
        row: list[tuple[int, int, int]] = []
        for seg in filter(None, text.split(",")):
            f = _vlq(seg)
            col += f[0]
            if len(f) >= 4:
                src += f[1]
                sline += f[2]
                row.append((col, src, sline))
        lines.append(row)
    return lines


def _where(stack: str, smap: dict, decoded, offset: int) -> tuple[str, int] | None:
    """(case file name, 1-based line) of the first stack frame inside a case's own code."""
    for m in re.finditer(r":(\d+):(\d+)\)?\s*$", stack, re.M):
        line, col = int(m.group(1)), int(m.group(2)) - 1
        if line == 1:
            col -= offset
        if not 1 <= line <= len(decoded):
            continue
        best = None
        for c, src, sline in decoded[line - 1]:
            if c <= col:
                best = (src, sline)
            else:
                break
        if best is None:
            continue
        name = Path(smap["sources"][best[0]]).name
        if re.fullmatch(r"case\d+\.jsx", name):
            return name, best[1] + 1
    return None


_PREFIX = "<!doctype html><html><head><meta charset='utf-8'></head><body><script>"


def run_detailed(cases: dict[str, tuple[str, str]], timeout: float = 240) -> dict[str, tuple[str, int | None]]:
    """{key: (result, line)}: the line is where a case's own code threw (from the stack and the source map), or
    None when it did not throw or threw outside its code; a build error's line comes from esbuild."""
    from code_coach.canvas.dom import run_pages

    if not cases:
        return {}
    names = {key: f"case{i}" for i, key in enumerate(cases)}
    work = Path(tempfile.mkdtemp(prefix="cc-react-"))
    try:
        js, bad = _bundle(work, cases)
        smap = _LAST_MAP
    finally:
        shutil.rmtree(work, ignore_errors=True)
    js = js.replace("</script", "<\\/script")
    page = _PREFIX + js + "</script></body></html>"
    got = run_pages({"react": page}, timeout=timeout)
    decoded = _decode(smap)
    out: dict[str, tuple[str, int | None]] = {}
    for key in cases:
        if key in bad:
            m = re.match(r"ERROR: does not build: line (\d+)", bad[key])
            out[key] = (bad[key], int(m.group(1)) if m else None)
            continue
        posted = got.get(key)
        if not posted:
            out[key] = ("ERROR: the page never finished (an endless loop?)", None)
            continue
        value, stack = posted[-1]["value"], posted[-1].get("stack", "")
        hit = _where(stack, smap, decoded, len(_PREFIX)) if stack else None
        line = hit[1] if hit and hit[0] == f"{names[key]}.jsx" else None
        out[key] = (value, line)
    return out


def run(cases: dict[str, tuple[str, str]], timeout: float = 240) -> dict[str, str]:
    """{key: what the probe returned} for every (code, probe) case."""
    from code_coach.canvas.dom import run_pages

    if not cases:
        return {}
    work = Path(tempfile.mkdtemp(prefix="cc-react-"))
    try:
        js, bad = _bundle(work, cases)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    js = js.replace("</script", "<\\/script")
    page = ("<!doctype html><html><head><meta charset='utf-8'></head><body><script>" + js
            + "</script></body></html>")
    got = run_pages({"react": page}, timeout=timeout)
    out = dict(bad)
    for key in cases:
        if key in out:
            continue
        posted = got.get(key)
        out[key] = posted[-1]["value"] if posted else "ERROR: the page never finished (an endless loop?)"
    return out


def run_program(code: str, timeout: float = 30, probe: str = PROGRAM_PROBE) -> tuple[str, str, int]:
    """(stdout, stderr, exit code) for one React program, the way engine.run_code reports a run."""
    why = missing()
    if why:
        return "", why, 1
    try:
        got, line = run_detailed({"program": (code, probe)}, timeout=timeout)["program"]
    except Exception as exc:  # a hung or missing Chrome is a failed run, never a crash of the route
        return "", f"React could not run: {exc}", 1
    if got.startswith("ERROR: "):
        # Like Node: the file and line first (when the program's own code threw), then the message.
        where = f"App.jsx:{line}\n" if line else ""
        return "", where + got[len("ERROR: "):], 1
    return got + "\n", "", 0


#: Appended to a Bug Hunt's program: mounts the component once per case, with the case's arguments as its props
#: (named by the hunt's params), and returns the kata marker line the judge reads. Every name it adds starts with
#: `__`, so it cannot clash with the program's own. A probe starts it (never the module's own evaluation), so its
#: act() calls never overlap the runner's.
HUNT_DRIVER = """
import {{ act as __act, createElement as __h }} from "react";
import {{ createRoot as __createRoot }} from "react-dom/client";
export default function __Hunt() {{ return null; }}
(globalThis.__hunts ??= {{}})[{key}] = async () => {{
  if (typeof {name} !== "function") return "<<<KATANAME>>>";
  const __params = {params};
  const __results = [];
  for (const __args of {cases}) {{
    const __before = JSON.stringify(__args);
    const __props = Object.fromEntries(__params.map((p, i) => [p, __args[i]]));
    const __box = document.createElement("div");
    document.body.append(__box);
    const __root = __createRoot(__box);
    try {{
      await __act(async () => {{ __root.render(__h({name}, __props)); }});
      __results.push({{ got: __box.innerHTML, changed: JSON.stringify(__args) !== __before }});
    }} catch (e) {{
      __results.push({{ error: (e && e.name ? e.name + ": " : "") + (e && e.message ? e.message : String(e)) }});
    }}
    try {{ await __act(async () => __root.unmount()); }} catch (e) {{ /* the case already says what broke */ }}
    __box.remove();
  }}
  return "<<<KATA>>>" + JSON.stringify(__results);
}};
"""


def hunt_program(code: str, name: str, params, cases, key: str = "hunt") -> tuple[str, str]:
    """(program, probe) for a Bug Hunt case batch: what the component renders for each case's props."""
    driver = HUNT_DRIVER.format(key=json.dumps(key), name=name, params=json.dumps(list(params)),
                                cases=json.dumps([list(c) for c in cases]))
    return code.rstrip() + "\n" + driver, f"return await globalThis.__hunts[{json.dumps(key)}]();"


def run_hunt(code: str, name: str, params, cases, timeout: float = 30) -> tuple[str, str, int]:
    """(stdout, stderr, exit code) of a hunt's cases, ready for the kata judge."""
    program, probe = hunt_program(code, name, params, cases)
    return run_program(program, timeout=timeout, probe=probe)
