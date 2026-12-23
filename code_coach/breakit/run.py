"""Run a round's code on inputs, for real, and say whether each one broke the promise."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from code_coach.breakit import Round, oracle, show

MARK = "<<<BREAKIT>>>"
TIMED_OUT = 124

_PY = '''

import json as _json
_out = []
for _args in _json.loads({cases!r}):
    _before = _json.dumps(_args)
    try:
        _got = {name}(*_args)
    except Exception as _e:
        _out.append({{"error": f"{{type(_e).__name__}}: {{_e}}"}})
        continue
    _out.append({{"value": _got, "show": repr(_got), "changed": _json.dumps(_args) != _before}})
print({mark!r} + _json.dumps(_out))
'''

# `plain` is false for what JSON cannot carry (NaN, Infinity, undefined, a function): never equal to an answer.
_JS = '''

;(() => {{
  const util = require("node:util");
  const out = JSON.parse({cases}).map((args) => {{
    const before = JSON.stringify(args);
    try {{
      const got = {name}(...args);
      const text = JSON.stringify(got);
      const plain = text !== undefined && util.isDeepStrictEqual(JSON.parse(text), got);
      return {{ value: plain ? got : null, plain, changed: JSON.stringify(args) !== before,
        show: typeof got === "string" ? JSON.stringify(got) : util.inspect(got, {{ breakLength: Infinity }}) }};
    }} catch (e) {{
      return {{ error: `${{e.name}}: ${{e.message}}` }};
    }}
  }});
  console.log({mark} + JSON.stringify(out));
}})();
'''


@dataclass(frozen=True)
class Try:
    broke: bool
    #: What came back and what should have, as the language writes them.
    got: str
    want: str
    #: "wrong" answer, "error", "changed" your list, "forever", or "" when it held.
    how: str = ""


def _same(got: Any, want: Any) -> bool:
    from code_coach.kata import _same as same

    return same(got, want)


def run_many(r: Round, inputs: list[tuple]) -> list[Try]:
    """Every input in one run. One that never finishes takes the whole run with it, so send those alone."""
    from code_coach.engine import run_code

    cases = json.dumps([list(a) for a in inputs])
    if r.language == "python":
        tail = _PY.format(cases=cases, name=r.name, mark=MARK)
    else:
        tail = _JS.format(cases=json.dumps(cases), name=r.name, mark=json.dumps(MARK))
    out, err, code = run_code(r.code.rstrip() + "\n" + tail, language=r.language)
    wants = [oracle(r, a) for a in inputs]
    if code == TIMED_OUT and len(inputs) == 1:
        return [Try(True, "nothing, it was still going", show(wants[0], r.language), "forever")]
    if MARK not in out:
        raise RuntimeError((err or out or f"exit code {code}").strip()[-400:])
    tries = []
    for want, raw in zip(wants, json.loads(out.split(MARK, 1)[1].splitlines()[0]), strict=True):
        shown = show(want, r.language)
        if "error" in raw:
            tries.append(Try(True, raw["error"], shown, "error"))
        elif not raw.get("plain", True) or not _same(raw["value"], want):
            tries.append(Try(True, raw["show"], shown, "wrong"))
        elif r.keeps and raw["changed"]:
            tries.append(Try(True, raw["show"], shown, "changed"))
        else:
            tries.append(Try(False, raw["show"], shown))
    return tries


def run_one(r: Round, args: tuple) -> Try:
    return run_many(r, [args])[0]
