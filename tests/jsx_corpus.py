"""Every piece of React code in Code Coach, for the JSX reader's coverage test (tests/test_explain_jsx.py)."""

from __future__ import annotations

import dataclasses
import importlib
import re

#: Where React code lives: modules whose strings are walked (dataclasses, tuples, lists and dicts, any depth).
MODULES = (
    "code_coach.react.content",
    "code_coach.canvas.content_react",
    "code_coach.slides.content_react_basics",
    "code_coach.slides.content_react_state",
    "code_coach.slides.content_react_effects",
    "code_coach.magnets.content_react",
    "code_coach.bughunt.content_react",
    "code_coach.errors.content_react",
    "code_coach.kata.predict_react",
    "code_coach.gotchas.content_react",
    "code_coach.workbook.emit_jsreact",
)

_REACT = re.compile(r"^\s*export\s+default\b|from\s+[\"']react|\buse(?:State|Effect|Ref|Reducer|Memo)\(|return\s*\(\s*\n\s*<|</\w+>",
                    re.M)


def _walk(x, out: list[str], seen: set[int], depth: int = 0) -> None:
    if depth > 8 or id(x) in seen:
        return
    seen.add(id(x))
    if isinstance(x, str):
        # Canvas checks (cc.*, expect) drive a page; they are not React code.
        if "\n" in x and _REACT.search(x) and not re.search(r"\bcc\.\w+\(|\bexpect\(", x):
            out.append(x)
    elif isinstance(x, dict):
        for v in x.values():
            _walk(v, out, seen, depth + 1)
    elif isinstance(x, (list, tuple, set, frozenset)):
        for v in x:
            _walk(v, out, seen, depth + 1)
    elif dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            _walk(getattr(x, f.name), out, seen, depth + 1)
    elif hasattr(x, "__dict__") and not isinstance(x, type) and type(x).__module__.startswith("code_coach"):
        for v in vars(x).values():
            _walk(v, out, seen, depth + 1)


def corpus() -> dict[str, list[str]]:
    """{module: [React code, ...]}, each piece once."""
    got: dict[str, list[str]] = {}
    for name in MODULES:
        mod = importlib.import_module(name)
        out: list[str] = []
        _walk([v for k, v in vars(mod).items() if not k.startswith("__") and not callable(v)], out, set())
        got[name] = list(dict.fromkeys(out))
    # The Workbook's React pages: their solutions are built by emit_jsreact, not kept as strings.
    from code_coach.workbook import emit_jsreact
    from code_coach.workbook.content_jsreact import JSREACT_PAGES

    built = []
    for p in JSREACT_PAGES:
        for e in p.exercises:
            built.append(emit_jsreact.solution("javascript", e.shape, e.args))
    got["code_coach.workbook.emit_jsreact"] = list(dict.fromkeys(built))
    return got
