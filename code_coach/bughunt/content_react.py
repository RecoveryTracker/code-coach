"""React hunts: bugs in components.

The function you call is a component, and what you pass are its props: the hunt
mounts `<Name a={...} b={...} />` in a real browser with React 19 (the runner's
`run_hunt`), lets its effects run, and the answer is the HTML it rendered. Props
are read-only, so a component that changes the arrays it was handed fails that
case even when the page looks right - the kata marker's "changed" rule, which is
exactly React's rule.

The bugs are the React ones: `{count && ...}` rendering a 0, a default prop that
does not cover null, `sort` reordering the parent's array, `setN(n + 1)` in a
loop, pushing into state and setting the same array, and index keys handing one
row's state to another.

The oracles are plain Python building the HTML a correct component renders; the
same rules as every hunt are checked by tests/test_bughunt_react.py.
"""

from __future__ import annotations

from html import escape

from code_coach.bughunt import REACT_FAMILY, Hunt

RX = REACT_FAMILY


def _t(value) -> str:
    """A value as React puts it in the page as text."""
    return escape(str(value), quote=False)


def _cart(count: int) -> str:
    badge = f"<b>{count} items</b>" if count > 0 else ""
    return f"<p>Cart{badge}</p>"


def _profile(name: str, size) -> str:
    px = 32 if size is None else size
    return (f'<div class="profile"><img alt="{_t(name)}" width="{px}" height="{px}">'
            f"<span>{_t(name)}</span></div>")


def _scores(scores: list) -> str:
    best = max(scores)
    items = "".join(f"<li>{s}</li>" for s in scores)
    return f"<div><b>Best: {best}</b><ol>{items}</ol></div>"


def _counter(start: int, steps: int) -> str:
    return f"<output>{start + steps}</output>"


def _order(qtys: list) -> str:
    items = "".join(f"<li>{_t(q)}</li>" for q in qtys)
    total = sum(int(q) for q in qtys)
    return f"<div><ul>{items}</ul><p>{total} things</p></div>"


def _tags(initial: list, extra) -> str:
    tags = list(initial) + ([extra] if extra else [])
    return f"<p>{_t(', '.join(tags))}</p>"


def _rows(names: list, add) -> str:
    rows = ([add] if add else []) + list(names)
    return "<ul>" + "".join(f"<li>{_t(n)}</li>" for n in rows) + "</ul>"


REACT_HUNTS: tuple[Hunt, ...] = (
    Hunt(
        id="hunt-react-zero-count",
        title="An empty cart says 0",
        family=RX,
        language="javascript",
        level=1,
        report="With three things in the cart the header reads 'Cart 3 items', which "
               "is right. Empty it and the header reads 'Cart0' - there is a stray "
               "zero stuck to the word.",
        name="Cart",
        params=("count",),
        start=(
            "function Badge({ count }) {\n"
            "  return <b>{count} items</b>;\n"
            "}\n"
            "\n"
            "export function Cart({ count }) {\n"
            "  return (\n"
            "    <p>\n"
            "      Cart\n"
            "      {count && <Badge count={count} />}\n"
            "    </p>\n"
            "  );\n"
            "}\n"
        ),
        fixed=(
            "function Badge({ count }) {\n"
            "  return <b>{count} items</b>;\n"
            "}\n"
            "\n"
            "export function Cart({ count }) {\n"
            "  return (\n"
            "    <p>\n"
            "      Cart\n"
            "      {count > 0 && <Badge count={count} />}\n"
            "    </p>\n"
            "  );\n"
            "}\n"
        ),
        solve=_cart,
        reported=(0,),
        cases=((3,), (1,), (0,), (12,)),
        cause="`count && <Badge />` is `count` itself when count is 0, and React "
              "renders a number as text, so the 0 lands on the page.",
        decoys=(
            "Badge is rendered with count 0 and prints just the number.",
            "JSX puts the whitespace after 'Cart' on the page as a 0.",
            "React turns false into the text '0' when it renders a condition.",
        ),
        lesson="React draws nothing for false, null and undefined - but 0 and NaN "
               "are numbers, and numbers are text. Put a real boolean on the left of "
               "`&&`: `count > 0 &&` or `!!count &&`.",
        hint="The report is about an empty cart. What is count then?",
        checks=(((0,), "<p>Cart</p>"), ((3,), "<p>Cart<b>3 items</b></p>")),
    ),
    Hunt(
        id="hunt-react-default-null",
        title="The avatar loses its size",
        family=RX,
        language="javascript",
        level=1,
        report="Profiles from the new API come with size set to null when the user "
               "never picked one, and their avatar has no width or height at all. "
               "Profiles that give a size look fine.",
        name="Profile",
        params=("name", "size"),
        start=(
            "const DEFAULT_SIZE = 32;\n"
            "\n"
            "function Avatar({ name, size = DEFAULT_SIZE }) {\n"
            "  return <img alt={name} width={size} height={size} />;\n"
            "}\n"
            "\n"
            "export function Profile({ name, size }) {\n"
            "  return (\n"
            "    <div className=\"profile\">\n"
            "      <Avatar name={name} size={size} />\n"
            "      <span>{name}</span>\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        fixed=(
            "const DEFAULT_SIZE = 32;\n"
            "\n"
            "function Avatar({ name, size }) {\n"
            "  return <img alt={name} width={size ?? DEFAULT_SIZE} height={size ?? DEFAULT_SIZE} />;\n"
            "}\n"
            "\n"
            "export function Profile({ name, size }) {\n"
            "  return (\n"
            "    <div className=\"profile\">\n"
            "      <Avatar name={name} size={size} />\n"
            "      <span>{name}</span>\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        solve=_profile,
        reported=("Bo", None),
        cases=(("Ada", 48), ("Bo", None), ("Cy", 16), ("Di", 32)),
        cause="A default in `{ size = DEFAULT_SIZE }` only replaces undefined. A "
              "prop set to null is a value, so size stays null and React leaves the "
              "attributes out.",
        decoys=(
            "Profile forgets to pass size down to Avatar.",
            "DEFAULT_SIZE is declared after Avatar reads it.",
            "React ignores width and height on an img unless they are strings.",
        ),
        lesson="Destructuring defaults, like parameter defaults, fire for undefined "
               "only. When data can say null for 'not set', fall back with `??`, which "
               "covers both.",
        hint="Try it the way the new API sends it: a name and null.",
        checks=((("Bo", None), '<div class="profile"><img alt="Bo" width="32" height="32"><span>Bo</span></div>'),
                (("Ada", 48), '<div class="profile"><img alt="Ada" width="48" height="48"><span>Ada</span></div>')),
    ),
    Hunt(
        id="hunt-react-sort-props",
        title="The full list comes out sorted",
        family=RX,
        language="javascript",
        level=2,
        report="The scoreboard should show the best score, then every score in the "
               "order they were played. For 3, 7, 5 the list underneath comes out "
               "7, 5, 3 - but it was played 3, 7, 5.",
        name="Scores",
        params=("scores",),
        start=(
            "function Top({ scores }) {\n"
            "  const best = scores.sort((a, b) => b - a)[0];\n"
            "  return <b>Best: {best}</b>;\n"
            "}\n"
            "\n"
            "function All({ scores }) {\n"
            "  return <ol>{scores.map((s, i) => <li key={i}>{s}</li>)}</ol>;\n"
            "}\n"
            "\n"
            "export function Scores({ scores }) {\n"
            "  return (\n"
            "    <div>\n"
            "      <Top scores={scores} />\n"
            "      <All scores={scores} />\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        fixed=(
            "function Top({ scores }) {\n"
            "  const best = [...scores].sort((a, b) => b - a)[0];\n"
            "  return <b>Best: {best}</b>;\n"
            "}\n"
            "\n"
            "function All({ scores }) {\n"
            "  return <ol>{scores.map((s, i) => <li key={i}>{s}</li>)}</ol>;\n"
            "}\n"
            "\n"
            "export function Scores({ scores }) {\n"
            "  return (\n"
            "    <div>\n"
            "      <Top scores={scores} />\n"
            "      <All scores={scores} />\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        solve=_scores,
        reported=([3, 7, 5],),
        cases=(([9, 5, 1],), ([3, 7, 5],), ([4],), ([1, 2],)),
        cause="`sort` reorders the array it is called on, and that array is the "
              "scores prop - the same array All is handed - so All renders it "
              "already sorted.",
        decoys=(
            "All uses the index as the key, so React reorders the items.",
            "`b - a` sorts the wrong way round and puts the best last.",
            "Top renders after All, so the best score is read from a sorted list.",
        ),
        lesson="Props are read-only: a component must never change what it was "
               "handed. `sort`, `reverse` and `splice` change the array in place; copy "
               "first (`[...xs].sort()`), or use `toSorted()`.",
        hint="Scores that were already played best-first look fine. Play them in "
             "another order.",
        checks=((([3, 7, 5],), "<div><b>Best: 7</b><ol><li>3</li><li>7</li><li>5</li></ol></div>"),
                (([4],), "<div><b>Best: 4</b><ol><li>4</li></ol></div>")),
    ),
    Hunt(
        id="hunt-react-stale-updates",
        title="Three steps go up by one",
        family=RX,
        language="javascript",
        level=2,
        report="The counter starts at a value and then takes some steps up, one at a "
               "time. Starting at 5 with 3 steps it shows 6. One step works.",
        name="Counter",
        params=("start", "steps"),
        start=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "export function Counter({ start, steps }) {\n"
            "  const [n, setN] = useState(start);\n"
            "  useEffect(() => {\n"
            "    for (let i = 0; i < steps; i++) {\n"
            "      setN(n + 1);\n"
            "    }\n"
            "  }, []);\n"
            "  return <output>{n}</output>;\n"
            "}\n"
        ),
        fixed=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "export function Counter({ start, steps }) {\n"
            "  const [n, setN] = useState(start);\n"
            "  useEffect(() => {\n"
            "    for (let i = 0; i < steps; i++) {\n"
            "      setN((v) => v + 1);\n"
            "    }\n"
            "  }, []);\n"
            "  return <output>{n}</output>;\n"
            "}\n"
        ),
        solve=_counter,
        reported=(5, 3),
        cases=((5, 1), (5, 3), (0, 0), (2, 4)),
        cause="`n` is the value from the render the effect belongs to, so every "
              "`setN(n + 1)` asks for the same number: start + 1.",
        decoys=(
            "React only keeps the first setN call of an effect.",
            "The loop stops after one step because i is never increased.",
            "useState(start) resets n to start on every render.",
        ),
        lesson="A state variable is a snapshot of one render; setting it does not "
               "change it in the code that is running. When the next value depends "
               "on the last, pass an updater: `setN((v) => v + 1)`.",
        hint="One step is fine. Take more than one.",
        checks=(((5, 3), "<output>8</output>"), ((5, 1), "<output>6</output>")),
    ),
    Hunt(
        id="hunt-react-string-qty",
        title="2 and 3 things make 023",
        family=RX,
        language="javascript",
        level=2,
        report="The order summary adds up the quantities. Typed into the form, "
               "'2' and '3' come out as '023 things'. Quantities from the saved "
               "order, which are numbers, add up fine.",
        name="Order",
        params=("qtys",),
        start=(
            "function Line({ qty }) {\n"
            "  return <li>{qty}</li>;\n"
            "}\n"
            "\n"
            "export function Order({ qtys }) {\n"
            "  const count = qtys.reduce((total, q) => total + q, 0);\n"
            "  return (\n"
            "    <div>\n"
            "      <ul>{qtys.map((q, i) => <Line key={i} qty={q} />)}</ul>\n"
            "      <p>{count} things</p>\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        fixed=(
            "function Line({ qty }) {\n"
            "  return <li>{qty}</li>;\n"
            "}\n"
            "\n"
            "export function Order({ qtys }) {\n"
            "  const count = qtys.reduce((total, q) => total + Number(q), 0);\n"
            "  return (\n"
            "    <div>\n"
            "      <ul>{qtys.map((q, i) => <Line key={i} qty={q} />)}</ul>\n"
            "      <p>{count} things</p>\n"
            "    </div>\n"
            "  );\n"
            "}\n"
        ),
        solve=_order,
        reported=(["2", "3"],),
        cases=(([2, 3],), (["2", "3"],), ([1],), ([4, "1"],)),
        cause="A form's value is always a string, and `0 + \"2\"` joins text, so "
              "the total is built up as \"023\" instead of being added.",
        decoys=(
            "Line renders each quantity twice, once per key.",
            "reduce starts from 0, which React shows in front of the total.",
            "React adds numbers and strings differently from plain JavaScript.",
        ),
        lesson="Everything an input gives you is a string, even with type=\"number\". "
               "Turn it into a number once, where it comes in (`Number(e.target.value)` "
               "or `valueAsNumber`), or where you do the arithmetic.",
        hint="Give it the quantities the way the form does: as text.",
        checks=(((["2", "3"],), "<div><ul><li>2</li><li>3</li></ul><p>5 things</p></div>"),
                (([2, 3],), "<div><ul><li>2</li><li>3</li></ul><p>5 things</p></div>")),
    ),
    Hunt(
        id="hunt-react-push-state",
        title="The new tag never shows",
        family=RX,
        language="javascript",
        level=3,
        report="The tag list starts with the saved tags and should add the one the "
               "user just typed. For tags 'a', 'b' and a new tag 'x' it still shows "
               "only 'a, b'. With no new tag it is right.",
        name="Tags",
        params=("initial", "extra"),
        start=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "export function Tags({ initial, extra }) {\n"
            "  const [tags, setTags] = useState(initial);\n"
            "  useEffect(() => {\n"
            "    if (extra) {\n"
            "      tags.push(extra);\n"
            "      setTags(tags);\n"
            "    }\n"
            "  }, []);\n"
            "  return <p>{tags.join(\", \")}</p>;\n"
            "}\n"
        ),
        fixed=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "export function Tags({ initial, extra }) {\n"
            "  const [tags, setTags] = useState(initial);\n"
            "  useEffect(() => {\n"
            "    if (extra) {\n"
            "      const next = [...tags, extra];\n"
            "      setTags(next);\n"
            "    }\n"
            "  }, []);\n"
            "  return <p>{tags.join(\", \")}</p>;\n"
            "}\n"
        ),
        solve=_tags,
        reported=(["a", "b"], "x"),
        cases=((["a", "b"], None), (["a", "b"], "x"), (["c"], ""), ([], "y")),
        cause="`push` changes the array React already holds, and `setTags` is then "
              "handed that same array: React sees no new value, so it does not "
              "render again.",
        decoys=(
            "setTags runs before push, so it stores the old list.",
            "An effect with [] cannot set state.",
            "join drops the last item of the list.",
        ),
        lesson="React decides whether state changed by identity (`Object.is`), not "
               "by looking inside. Treat state as read-only and set a NEW array or "
               "object: `[...tags, extra]`, `{ ...user, name }`.",
        hint="Leaving the new tag out works. Put one in.",
        checks=(((["a", "b"], "x"), "<p>a, b, x</p>"), ((["a", "b"], None), "<p>a, b</p>")),
    ),
    Hunt(
        id="hunt-react-index-keys",
        title="A new row copies the last one",
        family=RX,
        language="javascript",
        level=3,
        report="Adding a name to the top of the list should push the others down. "
               "For 'a', 'b' with 'z' added it shows a, b, b: the new name is "
               "nowhere and 'b' is there twice. Without an added name it is right.",
        name="List",
        params=("names", "add"),
        start=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "function Row({ label }) {\n"
            "  const [draft] = useState(label);\n"
            "  return <li>{draft}</li>;\n"
            "}\n"
            "\n"
            "export function List({ names, add }) {\n"
            "  const [rows, setRows] = useState(names);\n"
            "  useEffect(() => {\n"
            "    if (add) setRows([add, ...names]);\n"
            "  }, []);\n"
            "  return <ul>{rows.map((n, i) => <Row key={i} label={n} />)}</ul>;\n"
            "}\n"
        ),
        fixed=(
            "import { useEffect, useState } from \"react\";\n"
            "\n"
            "function Row({ label }) {\n"
            "  const [draft] = useState(label);\n"
            "  return <li>{draft}</li>;\n"
            "}\n"
            "\n"
            "export function List({ names, add }) {\n"
            "  const [rows, setRows] = useState(names);\n"
            "  useEffect(() => {\n"
            "    if (add) setRows([add, ...names]);\n"
            "  }, []);\n"
            "  return <ul>{rows.map((n) => <Row key={n} label={n} />)}</ul>;\n"
            "}\n"
        ),
        solve=_rows,
        reported=(["a", "b"], "z"),
        cases=((["a", "b"], None), (["a", "b"], "z"), (["c"], ""), (["p", "q", "r"], "o")),
        cause="With the index as the key, the row that was at position 0 is still "
              "'key 0' after the new name goes in front, so React keeps its state "
              "('a'); the only new Row is the last one, which starts from 'b'.",
        decoys=(
            "setRows puts add at the end of the list instead of the front.",
            "Row's useState runs again with the new label, but too late to show.",
            "React does not allow two rows with the same label.",
        ),
        lesson="A key tells React which item is which between renders. An index "
               "says 'the first one', whatever it holds, so state follows the "
               "position. Use a key that belongs to the item: an id, or a value that "
               "is unique in the list.",
        hint="The list is right until something is added. Add a name.",
        checks=(((["a", "b"], "z"), "<ul><li>z</li><li>a</li><li>b</li></ul>"),
                ((["a", "b"], None), "<ul><li>a</li><li>b</li></ul>")),
    ),
)
