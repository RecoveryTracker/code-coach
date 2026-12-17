"""Pages 268-277: JavaScript, React.

React the way the Workbook teaches everything: one idea a page, many short repetitions. Each exercise is a whole
module that ends in `export default`, and Check runs it in real React 19: the program "prints" what it logs, or
when it logs nothing, the HTML App renders (see code_coach/react/runner.py). Every prompt names the exact tags and
text, so the HTML is never a guess.

The order: one element, braces, props, lists with keys, conditions, children, filtering, tables, then state set from
an effect with updaters, and last the order components render and effects run.
"""

from __future__ import annotations

from code_coach.workbook import Exercise, Page
from code_coach.workbook.emit_jsreact import _expr_out, _filter_out, _props_out, _state_out

JS_ONLY = ("javascript",)
EXPORT = " Export App as the default."


def _page(page_id, number, name, teaches, example, shape, rows) -> Page:
    return Page(
        id=page_id,
        number=number,
        name=name,
        teaches=teaches,
        example=example,
        exercises=tuple(
            Exercise(id=f"{page_id}-{i + 1:02d}", prompt=prompt, shape=shape, args=args)
            for i, (prompt, args) in enumerate(rows)
        ),
        languages=JS_ONLY,
        tier="intermediate",
    )


# ── 268. One element ─────────────────────────────────────────

_RENDER = (("h1", "Hello, React"), ("p", "Welcome back"), ("h2", "Menu"), ("button", "Save"),
           ("strong", "Sale today"), ("em", "Maybe later"), ("h3", "Step one"), ("span", "New"),
           ("p", "Fish & chips"), ("h2", "Sign in"), ("button", "Next page"))

RENDER = _page(
    "react-render", 268, "React: a component",
    "A React component is a function whose name starts with a capital letter and returns JSX: what to show. "
    "Check mounts the default export in real React and compares the HTML it puts in the page.",
    "export default function App() {\n  return <h1>Hi</h1>;\n}\n\nprints: <h1>Hi</h1>",
    "react_render",
    [(f"Write a component App that renders a <{tag}> holding the text {text}.{EXPORT}", {"tag": tag, "text": text})
     for tag, text in _RENDER],
)


# ── 269. Braces ──────────────────────────────────────────────

_EXPR = (("Ada", 5, 7, "points"), ("Linus", 12, 30, "stars"), ("Grace", 3, 4, "badges"), ("Alan", 100, 1, "coins"),
         ("Margaret", 9, 9, "tasks"), ("Ken", 0, 8, "bugs"), ("Barbara", 21, 21, "votes"), ("Dennis", 7, 35, "lines"),
         ("Frances", 2, 2, "cups"), ("John", 64, 36, "moves"))

EXPR = _page(
    "react-expr", 269, "React: braces",
    "Inside JSX, braces hold any JavaScript expression and show its value as text. Keep the data in constants "
    "and work the number out in the render.",
    'const name = "Al";\nconst a = 1;\nconst b = 2;\n\nexport default function App() {\n'
    "  return <p>{name} has {a + b} cats</p>;\n}\n\nprints: <p>Al has 3 cats</p>",
    "react_expr",
    [(f'Keep const name = "{n}", const a = {a} and const b = {b}. App renders a <p> that reads '
      f'"{_expr_out({"name": n, "a": a, "b": b, "unit": u})[3:-4]}", with the total worked out as '
      f"{{a + b}}.{EXPORT}", {"name": n, "a": a, "b": b, "unit": u})
     for n, a, b, u in _EXPR],
)


# ── 270. Props ───────────────────────────────────────────────

_PROPS = (
    (("Mail", 3), ("Chat", 0)),
    (("Likes", 12), ("Shares", 4), ("Saves", 1)),
    (("Red", 7),),
    (("Apples", 2), ("Pears", 5)),
    (("Open", 9), ("Closed", 14), ("Draft", 2)),
    (("Wins", 6), ("Losses", 6)),
    (("Steps", 8000), ("Floors", 11)),
    (("Errors", 0), ("Warnings", 3), ("Notes", 21)),
    (("Tea", 2), ("Cake", 1)),
    (("Up", 5), ("Down", 2), ("Left", 0), ("Right", 1)),
)


def _badges(pairs) -> str:
    return ", ".join(f"{l} {c}" for l, c in pairs)


PROPS = _page(
    "react-props", 270, "React: props",
    "Attributes on a component arrive as one object, its props. A component written once can be used many times "
    "with different props. Pass numbers in braces: count={3}.",
    "function Hi({ name }) {\n  return <b>{name}</b>;\n}\n\nexport default function App() {\n"
    '  return <div><Hi name="Al" /><Hi name="Bo" /></div>;\n}\n\nprints: <div><b>Al</b><b>Bo</b></div>',
    "react_props",
    [("Write a component Badge that takes label and count and renders <span>label: count</span>. "
      f"App renders a <div> holding one Badge for each of: {_badges(pairs)}, in that order. "
      f"The page should read {_props_out({'badges': pairs})}.{EXPORT}", {"badges": [list(p) for p in pairs]})
     for pairs in _PROPS],
)


# ── 271. Lists ───────────────────────────────────────────────

_LIST = (("ul", ("apple", "pear", "fig")), ("ol", ("wake", "stretch", "code")), ("ul", ("red", "green")),
         ("ol", ("mix", "bake", "cool", "eat")), ("ul", ("Ada",)), ("ul", ("milk", "eggs", "bread", "jam", "tea")),
         ("ol", ("plan", "build", "test")), ("ul", ("salt & pepper", "oil")),
         ("ol", ("north", "east", "south", "west")), ("ul", ("bread", "butter")))

LIST = _page(
    "react-list", 271, "React: lists and keys",
    "map turns an array of data into an array of elements, and React shows them in order. Every item needs a key "
    "unique among its siblings, here the string itself; the key never reaches the page.",
    'const pets = ["cat", "dog"];\n\nexport default function App() {\n'
    "  return <ul>{pets.map((p) => <li key={p}>{p}</li>)}</ul>;\n}\n\nprints: <ul><li>cat</li><li>dog</li></ul>",
    "react_list",
    [(f"Keep const items = [{', '.join(repr(x).replace(chr(39), chr(34)) for x in items)}]. App renders a <{tag}> "
      f"with one <li> per item, made with map and a key.{EXPORT}", {"tag": tag, "items": list(items)})
     for tag, items in _LIST],
)


# ── 272. Conditions ──────────────────────────────────────────

_COND = (("Tea", 4), ("Coffee", 0), ("Cake", 1), ("Scones", 0), ("Juice", 12), ("Toast", 0), ("Soup", 3),
         ("Pie", 0), ("Buns", 6), ("Jam", 0))

COND = _page(
    "react-cond", 272, "React: conditions",
    "JSX has no if, but braces take any expression, so the ternary operator chooses: cond ? this : that. A template "
    "literal builds the text with the number in it.",
    'const left = 2;\n\nexport default function App() {\n  return <p>{left > 0 ? "open" : "closed"}</p>;\n}\n\n'
    "prints: <p>open</p>",
    "react_cond",
    [(f'Keep const name = "{n}" and const stock = {s}. App renders <p>name: N left</p> when stock is more than 0, '
      f"else <p>name: sold out</p>, choosing with ? :.{EXPORT}", {"name": n, "stock": s})
     for n, s in _COND],
)


# ── 273. Children ────────────────────────────────────────────

_CHILDREN = (("Tip", "Drink water"), ("News", "We moved"), ("Note", "Back at 5"), ("Hours", "Open 9 to 5"),
             ("Warning", "Wet floor"), ("Recipe", "Mix, then bake"), ("Weather", "Sunny all day"),
             ("Q & A", "Ask anything"), ("Sale", "Half price"), ("Help", "Call 555 0101"))

CHILDREN = _page(
    "react-children", 273, "React: children",
    "Whatever sits between a component's opening and closing tags arrives as its children prop; the component "
    "puts {children} where it should go. That is how a Card or a Layout wraps other content.",
    "function Box({ children }) {\n  return <div>{children}</div>;\n}\n\nexport default function App() {\n"
    "  return <Box><i>hi</i></Box>;\n}\n\nprints: <div><i>hi</i></div>",
    "react_children",
    [(f"Write Card({{ title, children }}) that renders a <section> holding an <h2> with the title and then the "
      f'children. App renders a Card titled "{t}" wrapping <p>{b}</p>.{EXPORT}', {"title": t, "body": b})
     for t, b in _CHILDREN],
)


# ── 274. Filtering ───────────────────────────────────────────

_FILTER = (
    (("Shop", False), ("Cook", True), ("Read", False)),
    (("Run", True), ("Swim", True), ("Ride", False)),
    (("Email Sam", False),),
    (("Wash up", True), ("Hoover", False), ("Dust", False), ("Bins", True)),
    (("Plan", False), ("Build", False), ("Ship", False)),
    (("Call Mum", True), ("Pay rent", False)),
    (("Water plants", False), ("Feed cat", True), ("Walk dog", False), ("Post letter", False)),
    (("Fix bug", True), ("Write test", False)),
    (("Pack", False), ("Lock up", False)),
    (("Book table", True), ("Buy flowers", False), ("Iron shirt", True)),
)


def _tasks(tasks) -> str:
    return "; ".join(f"{t} ({'done' if d else 'open'})" for t, d in tasks)


FILTER = _page(
    "react-filter", 274, "React: filter, then render",
    "Work out what to show before the return: filter the data, then map what is left to elements and show how many "
    "there are. A fragment <>...</> returns the list and the count side by side.",
    "const xs = [1, 2, 3];\n\nexport default function App() {\n  const big = xs.filter((x) => x > 1);\n"
    "  return <><b>{big.join()}</b><i>{big.length}</i></>;\n}\n\nprints: <b>2,3</b><i>2</i>",
    "react_filter",
    [(f"tasks holds {{ text, done }} objects: {_tasks(tasks)}. App renders a <ul> of the open tasks' text, one "
      f"<li> each, then <p>N left</p>, inside a fragment. The page should read "
      f"{_filter_out({'tasks': tasks})}.{EXPORT}", {"tasks": [list(t) for t in tasks]})
     for tasks in _FILTER],
)


# ── 275. Tables ──────────────────────────────────────────────

_TABLE = (
    (("Ada", 90), ("Bo", 72)),
    (("Cy", 55),),
    (("Dee", 81), ("Eli", 64), ("Fay", 99)),
    (("Gus", 40), ("Hal", 41)),
    (("Ivy", 100), ("Jo", 0), ("Kim", 50)),
    (("Lee", 77), ("Max", 88)),
    (("Ned", 12), ("Ola", 34), ("Pat", 56), ("Quin", 78)),
    (("Ray", 63),),
    (("Sue", 95), ("Tom", 47)),
    (("Uma", 30), ("Vic", 60), ("Wes", 90)),
)

TABLE = _page(
    "react-table", 275, "React: tables",
    "An array of objects becomes rows: map each object to a <tr> with a key, and each field to a <td>. Write the "
    "<tbody> yourself: React builds exactly the tags you write.",
    'const rows = [{ n: "A", s: 1 }];\n\nexport default function App() {\n  return <table><tbody>\n'
    "    {rows.map((r) => <tr key={r.n}><td>{r.n}</td><td>{r.s}</td></tr>)}\n  </tbody></table>;\n}",
    "react_table",
    [(f"rows holds {{ name, score }} objects: {', '.join(f'{n} {s}' for n, s in rows)}. App renders a <table> with "
      f"a <tbody> and one <tr> per row: a <td> with the name, then a <td> with the score.{EXPORT}",
      {"rows": [list(r) for r in rows]})
     for rows in _TABLE],
)


# ── 276. State ───────────────────────────────────────────────

_STATE = ((0, 1, 3), (10, 5, 2), (100, -1, 4), (7, 7, 1), (0, 10, 5), (50, -5, 3), (1, 2, 4), (-3, 3, 2), (5, 0, 3),
          (20, 4, 5))

STATE = _page(
    "react-state", 276, "React: state and updaters",
    "useState gives a value and a setter. Pass the setter a function, c => c + 1, and each call builds on the one "
    "before. An effect with an empty list runs once after the first render; React then renders again with the result.",
    'import { useEffect, useState } from "react";\n\nexport default function App() {\n'
    "  const [n, setN] = useState(0);\n  useEffect(() => {\n    setN((c) => c + 2);\n  }, []);\n"
    "  return <b>{n}</b>;\n}\n\nprints: <b>2</b>",
    "react_state",
    [(f"App keeps count in state, starting at {s}. An effect that runs once calls setCount {k} "
      f"time{'s' if k > 1 else ''} with an updater that adds {st}. App renders <p>Count: N</p>, which should read "
      f"{_state_out({'start': s, 'step': st, 'times': k})}.{EXPORT}", {"start": s, "step": st, "times": k})
     for s, st, k in _STATE],
)


# ── 277. Effect order ────────────────────────────────────────

_EFFECTS = (("App", "Child"), ("Page", "Header"), ("App", "List", "Item"), ("Shop", "Cart"),
            ("Layout", "Nav", "Link"), ("Game", "Board"), ("App", "Panel", "Row", "Cell"), ("Root", "Leaf"),
            ("Menu", "Option"), ("Form", "Field", "Input"))

EFFECTS = _page(
    "react-effects", 277, "React: render and effect order",
    "Components render from the top down, then React runs the effects from the bottom up: a child's effect before "
    "its parent's. Log both and the order is there to read.",
    'import { useEffect } from "react";\n\nfunction Kid() {\n  console.log("render Kid");\n'
    '  useEffect(() => console.log("effect Kid"), []);\n  return <p>kid</p>;\n}\n\n'
    "export default function App() {\n"
    '  console.log("render App");\n  useEffect(() => console.log("effect App"), []);\n  return <Kid />;\n}\n\n'
    "prints:\nrender App\nrender Kid\neffect Kid\neffect App",
    "react_effects",
    [(f"Write {' -> '.join(names)}: each component renders the next one, and the last renders <p> with its own "
      f'name. Each logs "render <its name>" while rendering and "effect <its name>" in an effect that runs once. '
      f"The first, {names[0]}, is the default export.", {"names": list(names)})
     for names in _EFFECTS],
)


JSREACT_PAGES: tuple[Page, ...] = (RENDER, EXPR, PROPS, LIST, COND, CHILDREN, FILTER, TABLE, STATE, EFFECTS)
