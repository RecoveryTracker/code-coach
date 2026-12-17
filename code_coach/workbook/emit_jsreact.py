"""JavaScript: React, pages 268-277.

Each exercise is a React module: components and an `export default App`. The app runs it in real React 19
(`engine.run_code` hands a module with a default export to `code_coach/react/runner.py`), and it "prints" by the one
rule React programs follow here: every console.log, one a line, or when it logs nothing, the HTML App renders.

The oracle never runs React. Each answer below is the HTML (or the log lines) worked out in Python from the
arguments, by React's rules: elements become tags in order, text is escaped, nothing is added between siblings,
effects run after rendering with a child's before its parent's. tests/test_workbook_jsreact.py then holds the
reference programs to React.
"""

from __future__ import annotations

import html

from code_coach.workbook.complexity import Cost
from code_coach.workbook.emit import Shape

LANGUAGES: tuple[str, ...] = ("javascript",)

SHAPES: tuple[Shape, ...] = (
    Shape("react_render", "a component that returns one element"),
    Shape("react_expr", "braces in JSX: a value worked out in the render"),
    Shape("react_props", "a component with props, used several times"),
    Shape("react_list", "an array rendered as a list with map and key"),
    Shape("react_cond", "a condition in JSX: one thing or another"),
    Shape("react_children", "a component that wraps its children"),
    Shape("react_filter", "filtering data, then rendering it and a count"),
    Shape("react_table", "an array of objects rendered as table rows"),
    Shape("react_state", "state set from an effect with updater functions"),
    Shape("react_effects", "the order components render and their effects run"),
)

SHAPE_IDS: tuple[str, ...] = tuple(s.id for s in SHAPES)


def handles(shape: str) -> bool:
    return shape in SHAPE_IDS


def _t(s: str) -> str:
    """Text as React puts it in the page: escaped, like innerHTML shows it."""
    return html.escape(s, quote=False)


def _s(s: str) -> str:
    """A JavaScript string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# ── The reference programs ───────────────────────────────────

def _render(a: dict) -> str:
    return (f"export default function App() {{\n"
            f"  return <{a['tag']}>{a['text']}</{a['tag']}>;\n"
            f"}}")


def _render_out(a: dict) -> str:
    return f"<{a['tag']}>{_t(a['text'])}</{a['tag']}>"


def _expr(a: dict) -> str:
    return (f"const name = {_s(a['name'])};\n"
            f"const a = {a['a']};\n"
            f"const b = {a['b']};\n\n"
            f"export default function App() {{\n"
            f"  return <p>{{name}} has {{a + b}} {a['unit']}</p>;\n"
            f"}}")


def _expr_out(a: dict) -> str:
    return f"<p>{_t(a['name'])} has {a['a'] + a['b']} {_t(a['unit'])}</p>"


def _props(a: dict) -> str:
    uses = "".join(f"<Badge label={_s(l)} count={{{c}}} />" for l, c in a["badges"])
    return ("function Badge({ label, count }) {\n"
            "  return <span>{label}: {count}</span>;\n"
            "}\n\n"
            "export default function App() {\n"
            f"  return <div>{uses}</div>;\n"
            "}")


def _props_out(a: dict) -> str:
    return "<div>" + "".join(f"<span>{_t(l)}: {c}</span>" for l, c in a["badges"]) + "</div>"


def _list(a: dict) -> str:
    items = ", ".join(_s(x) for x in a["items"])
    return (f"const items = [{items}];\n\n"
            "export default function App() {\n"
            f"  return <{a['tag']}>{{items.map((x) => <li key={{x}}>{{x}}</li>)}}</{a['tag']}>;\n"
            "}")


def _list_out(a: dict) -> str:
    return f"<{a['tag']}>" + "".join(f"<li>{_t(x)}</li>" for x in a["items"]) + f"</{a['tag']}>"


def _cond(a: dict) -> str:
    return (f"const name = {_s(a['name'])};\n"
            f"const stock = {a['stock']};\n\n"
            "export default function App() {\n"
            "  return <p>{name}: {stock > 0 ? `${stock} left` : \"sold out\"}</p>;\n"
            "}")


def _cond_out(a: dict) -> str:
    shown = f"{a['stock']} left" if a["stock"] > 0 else "sold out"
    return f"<p>{_t(a['name'])}: {shown}</p>"


def _children(a: dict) -> str:
    return ("function Card({ title, children }) {\n"
            "  return (\n"
            "    <section>\n"
            "      <h2>{title}</h2>\n"
            "      {children}\n"
            "    </section>\n"
            "  );\n"
            "}\n\n"
            "export default function App() {\n"
            f"  return <Card title={_s(a['title'])}><p>{a['body']}</p></Card>;\n"
            "}")


def _children_out(a: dict) -> str:
    return f"<section><h2>{_t(a['title'])}</h2><p>{_t(a['body'])}</p></section>"


def _filter(a: dict) -> str:
    rows = ",\n".join(f"  {{ text: {_s(t)}, done: {'true' if d else 'false'} }}" for t, d in a["tasks"])
    return (f"const tasks = [\n{rows},\n];\n\n"
            "export default function App() {\n"
            "  const open = tasks.filter((t) => !t.done);\n"
            "  return (\n"
            "    <>\n"
            "      <ul>{open.map((t) => <li key={t.text}>{t.text}</li>)}</ul>\n"
            "      <p>{open.length} left</p>\n"
            "    </>\n"
            "  );\n"
            "}")


def _filter_out(a: dict) -> str:
    open_ = [t for t, d in a["tasks"] if not d]
    return "<ul>" + "".join(f"<li>{_t(t)}</li>" for t in open_) + f"</ul><p>{len(open_)} left</p>"


def _table(a: dict) -> str:
    rows = ",\n".join(f"  {{ name: {_s(n)}, score: {s} }}" for n, s in a["rows"])
    return (f"const rows = [\n{rows},\n];\n\n"
            "export default function App() {\n"
            "  return (\n"
            "    <table>\n"
            "      <tbody>\n"
            "        {rows.map((r) => (\n"
            "          <tr key={r.name}><td>{r.name}</td><td>{r.score}</td></tr>\n"
            "        ))}\n"
            "      </tbody>\n"
            "    </table>\n"
            "  );\n"
            "}")


def _table_out(a: dict) -> str:
    body = "".join(f"<tr><td>{_t(n)}</td><td>{s}</td></tr>" for n, s in a["rows"])
    return f"<table><tbody>{body}</tbody></table>"


def _state(a: dict) -> str:
    calls = "\n".join(f"    setCount((c) => c + {a['step']});" for _ in range(a["times"]))
    return ('import { useEffect, useState } from "react";\n\n'
            "export default function App() {\n"
            f"  const [count, setCount] = useState({a['start']});\n"
            "  useEffect(() => {\n"
            f"{calls}\n"
            "  }, []);\n"
            "  return <p>Count: {count}</p>;\n"
            "}")


def _state_out(a: dict) -> str:
    return f"<p>Count: {a['start'] + a['step'] * a['times']}</p>"


def _effects(a: dict) -> str:
    names = a["names"]
    parts = ['import { useEffect } from "react";', ""]
    for i in range(len(names) - 1, -1, -1):
        n = names[i]
        inner = f"<{names[i + 1]} />" if i + 1 < len(names) else f"<p>{n}</p>"
        head = "export default function" if i == 0 else "function"
        parts += [f"{head} {n}() {{",
                  f'  console.log("render {n}");',
                  f'  useEffect(() => console.log("effect {n}"), []);',
                  f"  return {inner};",
                  "}", ""]
    return "\n".join(parts).rstrip()


def _effects_out(a: dict) -> str:
    names = a["names"]
    return "\n".join([f"render {n}" for n in names] + [f"effect {n}" for n in reversed(names)])


_BUILDERS = {
    "react_render": _render,
    "react_expr": _expr,
    "react_props": _props,
    "react_list": _list,
    "react_cond": _cond,
    "react_children": _children,
    "react_filter": _filter,
    "react_table": _table,
    "react_state": _state,
    "react_effects": _effects,
}

_ORACLES = {
    "react_render": _render_out,
    "react_expr": _expr_out,
    "react_props": _props_out,
    "react_list": _list_out,
    "react_cond": _cond_out,
    "react_children": _children_out,
    "react_filter": _filter_out,
    "react_table": _table_out,
    "react_state": _state_out,
    "react_effects": _effects_out,
}


def solution(language: str, shape: str, args: dict) -> str | None:
    if language not in LANGUAGES:
        return None
    build = _BUILDERS.get(shape)
    return build(args) if build else None


def expected_output(shape: str, args: dict, value=None) -> str:
    oracle = _ORACLES.get(shape)
    if oracle is None:
        raise KeyError(shape)
    return oracle(args)


NOTES: dict[str, Cost] = {
    "react_render": Cost("O(1)", "Constant: one element, built once per render."),
    "react_expr": Cost("O(1)", "Constant: one sum and one element per render."),
    "react_props": Cost("O(n)", "Linear: one Badge per item written out, each a constant amount of work."),
    "react_list": Cost("O(n)", "Linear: map makes one <li> per item, and React adds each to the page once."),
    "react_cond": Cost("O(1)", "Constant: one comparison picks one of two texts."),
    "react_children": Cost("O(1)", "Constant: the children are passed along, not copied or walked."),
    "react_filter": Cost("O(n)", "Linear: filter reads every task once, then map renders the ones left."),
    "react_table": Cost("O(n)", "Linear: one row per object, each with two cells."),
    "react_state": Cost("O(k)", "Linear in the number of queued updates: React applies each updater in turn, "
                                "then renders once."),
    "react_effects": Cost("O(n)", "Linear in the depth: each component renders once and runs its effect once."),
}


def for_shape(shape: str) -> Cost | None:
    return NOTES.get(shape)
