"""How the slide oracle runs one slide's code in each language with decks.

`run(language, code, scratch)` returns (exit_code, stdout, stderr), or a str saying why it cannot run here (a missing
or too-old toolchain): the test skips on that, so a machine without Swift still checks everything else. A language
with no runner raises KeyError: decks must not get ahead of their oracle.

React slides are JavaScript decks whose code has a default export: they are mounted in React 19 in headless
Chrome (tests/react_oracle.py), all in one batch, and print what they logged, else the HTML they render.

Each runner writes the slide's code into `scratch` (a fresh temporary directory) as a whole file, so a slide is a
complete program. Keep the commands boring and cross-platform: the suite also runs on Windows.
"""

from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TIMEOUT = 120  # Swift and Java compile on every run; generous so a cold cache is not a failure


def _exec(cmd: list[str], scratch: str) -> tuple[int, str, str]:
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT, cwd=scratch)
    return r.returncode, r.stdout, r.stderr


def _version(cmd: list[str]) -> tuple[int, ...]:
    """The first dotted number a `--version`-style command prints (stdout or stderr), e.g. (25, 9, 0)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ()
    m = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", r.stdout + r.stderr)
    return tuple(int(g) for g in m.groups() if g is not None) if m else ()


def _write(scratch: str, name: str, code: str) -> None:
    Path(scratch, name).write_text(code + "\n", encoding="utf-8")


def _python(code: str, scratch: str):
    return _exec([sys.executable, "-I", "-c", code], scratch)


def _is_react(code: str) -> bool:
    from tests import react_oracle

    return react_oracle.is_react(code)


def _probe() -> str:
    from tests import react_oracle

    return react_oracle.PROGRAM_PROBE


@functools.lru_cache(maxsize=1)
def _react_batch() -> dict[str, str]:
    """Every React slide in every deck, run in ONE headless Chrome (tests/react_oracle.py)."""
    from code_coach import slides
    from tests import react_oracle

    codes = {s.code for d in slides.DECKS for s in d.slides if s.code and _is_react(s.code)}
    return react_oracle.run({c: (c, _probe()) for c in codes})


def _react(code: str, scratch: str):
    from tests import react_oracle

    why = react_oracle.missing()
    if why:
        return why
    got = _react_batch().get(code)
    if got is None:
        got = react_oracle.run({code: (code, _probe())})[code]
    if got.startswith("ERROR:"):
        return (1, "", got)
    return (0, got + "\n", "")


def _javascript(code: str, scratch: str):
    if _is_react(code):
        return _react(code, scratch)
    node = shutil.which("node")
    if node is None:
        return "node is not installed"
    _write(scratch, "main.mjs", code)  # an ES module, so top-level await works
    return _exec([node, "main.mjs"], scratch)


def _typescript(code: str, scratch: str):
    # Node runs .mts files itself by erasing the types (unflagged since 23.6), so slides stick to erasable syntax:
    # no enum, namespace or constructor parameter properties.
    node = shutil.which("node")
    if node is None:
        return "node is not installed"
    if _version([node, "--version"]) < (23, 6):
        return "node 23.6+ is needed to run TypeScript directly"
    _write(scratch, "main.mts", code)
    return _exec([node, "--no-warnings", "main.mts"], scratch)


def _c_family(code: str, scratch: str, *, cpp: bool):
    names = ("c++", "clang++", "g++") if cpp else ("cc", "clang", "gcc")
    compiler = next((p for p in map(shutil.which, names) if p), None)
    if compiler is None:
        return f"no {'C++' if cpp else 'C'} compiler found"
    src = "main.cpp" if cpp else "main.c"
    _write(scratch, src, code)
    exe = "main.exe" if os.name == "nt" else "main"
    std = "-std=c++20" if cpp else "-std=c17"
    rc, out, err = _exec([compiler, std, "-Wall", "-O0", src, "-o", exe] + ([] if cpp else ["-lm"]), scratch)
    if rc != 0:
        return rc, out, "compile failed:\n" + err
    return _exec([str(Path(scratch, exe))], scratch)


def _java(code: str, scratch: str):
    # Compact source files (`void main() { IO.println(...); }`) are standard from Java 25.
    java = shutil.which("java")
    if java is None:
        return "java is not installed"
    if _version([java, "-version"])[:1] < (25,):
        return "Java 25+ is needed for compact source files"
    _write(scratch, "Main.java", code)
    return _exec([java, "Main.java"], scratch)


def _swift(code: str, scratch: str):
    swift = shutil.which("swift")
    if swift is None:
        return "swift is not installed"
    _write(scratch, "main.swift", code)
    return _exec([swift, "main.swift"], scratch)


def _dart(code: str, scratch: str):
    dart = shutil.which("dart")
    if dart is None:
        return "dart is not installed"
    _write(scratch, "main.dart", code)
    return _exec([dart, "run", "main.dart"], scratch)


def _ruby(code: str, scratch: str):
    ruby = shutil.which("ruby")
    if ruby is None:
        return "ruby is not installed"
    _write(scratch, "main.rb", code)
    return _exec([ruby, "main.rb"], scratch)


def _sql(code: str, scratch: str):
    # Exactly what the app's own Run button does: the sample users/orders database, a fresh copy every time.
    from code_coach.sql_runner import run_sql

    out, err, rc = run_sql(code)
    return rc, out, err


RUNNERS = {
    "python": _python,
    "javascript": _javascript,
    "typescript": _typescript,
    "c": lambda code, scratch: _c_family(code, scratch, cpp=False),
    "cpp": lambda code, scratch: _c_family(code, scratch, cpp=True),
    "java": _java,
    "swift": _swift,
    "dart": _dart,
    "ruby": _ruby,
    "sql": _sql,
}


def run(language: str, code: str, scratch: str):
    return RUNNERS[language](code, scratch)
