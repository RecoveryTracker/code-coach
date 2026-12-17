"""Explain my code for React: JSX and hooks, read line by line.

JavaScript's reader (explain_js.py) read `<p>` as "is less than p is greater than", so React code got "does not read
JSX yet". This reader goes line by line like that one and hands it every line that is plain JavaScript; it reads the
rest itself:

- imports from react / react-dom, component definitions (a capitalised function or arrow, `export default`);
- hooks: useState, useReducer, useRef, useMemo, useCallback, useContext, useEffect / useLayoutEffect (with what its
  dependency list means, read from the line that closes it), the cleanup an effect returns;
- the setters and dispatchers those hooks hand out, and `ref.current = ...`;
- JSX: elements and their attributes (events, controlled inputs, keys, class names), components and their props,
  fragments, text, `{value}`, `{list.map(...)}`, `{cond && ...}`, `{cond ? a : b}`, multi-line tags;
- `createRoot(...).render(<App />)`.

The sentences that state how React behaves are the FACTS below; tests/test_explain_jsx.py runs a React program for
each in headless Chrome (code_coach.react.runner) and fails for a fact with no check. A line nobody reads gets the
row FALLBACK, never a guess. The output note comes from a real run: what the program logged, or what it put on the
page.
"""

from __future__ import annotations

import re
from typing import Any

from code_coach.explain_js import _depth_of, _describe_line

FALLBACK = "A line this reader does not break down yet."

#: How React behaves, said once per explanation where the code relies on it. Every key is held to a real run.
FACTS = {
    "effect_every": "With no list after it, React runs it after every draw.",
    "effect_once": "With an empty list [], React runs it once, after the first draw.",
    "effect_deps": "React runs it after the first draw, then after any draw where something in its list changed.",
    "cleanup": "React runs this cleanup before the effect runs again, and when the component leaves the page.",
    "snapshot": "The state's name keeps its old value until that next draw: the change shows in the next one.",
    "updater": "The function is given the latest value, so several of these in a row each count.",
    "ref": "Changing .current does not draw the component again.",
    "and_zero": "Careful: when the left side is 0, the 0 itself is shown.",
    "memo": "It is worked out again only when something in its list changed.",
    "call_in_handler": "The call runs while the component is drawn, not on the event: the attribute gets what it "
                       "returns. Write () => ... to run it on the event.",
    "reducer": "dispatch(action) calls the reducer with the state and the action, and the component is drawn again "
               "with what it returns.",
}

_NAME = r"[A-Za-z_$][\w$]*"
_JS_START = re.compile(
    r"^(?:const|let|var|return|if|else|for|while|do|switch|case|default|break|continue|function|async|await|"
    r"throw|try|catch|finally|import|export|class|new)\b"
)
_STRUCTURAL = re.compile(r"^[\s\)\]\}\(;,{]*$|^[)\]}]+[)\]};,]*$")


def _plain(s: str, limit: int = 60) -> str:
    s = " ".join(s.split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _join(names: list[str], word: str = "and") -> str:
    names = list(dict.fromkeys(names))
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + f" {word} {names[-1]}"


# ── Reading one JSX tag ──────────────────────────────────────────────────────────────────────────────────────────


def _braced(s: str, i: int) -> int:
    """Index just past the `{...}` that starts at s[i] (strings and template literals skipped)."""
    depth = 0
    quote = ""
    while i < len(s):
        c = s[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = ""
        elif c in "\"'`":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(s)


def _attrs(s: str, i: int) -> tuple[list[tuple[str, str | None]], int, str]:
    """Attributes from s[i:], until `>` or `/>`: ([(name, value or None)], index after the end, "" | ">" | "/>")."""
    out: list[tuple[str, str | None]] = []
    n = len(s)
    while i < n:
        while i < n and s[i].isspace():
            i += 1
        if i >= n:
            return out, i, ""
        if s.startswith("/>", i):
            return out, i + 2, "/>"
        if s[i] == ">":
            return out, i + 1, ">"
        if s[i] == "{":  # {...spread}
            j = _braced(s, i)
            out.append(("{" + s[i + 1:j - 1].strip() + "}", None))
            i = j
            continue
        m = re.match(r"[A-Za-z_:][\w:.-]*", s[i:])
        if not m:
            return out, i, ""
        name = m.group(0)
        i += len(name)
        while i < n and s[i] == " ":
            i += 1
        value: str | None = None
        if i < n and s[i] == "=":
            i += 1
            while i < n and s[i] == " ":
                i += 1
            if i < n and s[i] in "\"'":
                q = s[i]
                j = s.find(q, i + 1)
                j = n if j < 0 else j
                value = s[i:j + 1]
                i = j + 1
            elif i < n and s[i] == "{":
                j = _braced(s, i)
                value = s[i:j]
                i = j
        out.append((name, value))
    return out, i, ""


def _inner(v: str | None) -> str:
    """The code inside `{...}`, or the quoted text as written."""
    if v is None:
        return ""
    v = v.strip()
    if v.startswith("{") and v.endswith("}"):
        return v[1:-1].strip()
    return v


def _handler(v: str | None) -> str:
    """What an event attribute's value does, in words."""
    code = _inner(v)
    m = re.fullmatch(rf"\(?\s*(?:{_NAME})?\s*\)?\s*=>\s*(.+)", code, re.S)
    if m:
        body = m.group(1).strip()
        if body.startswith("{"):
            return "runs the function written here"
        return f"runs {_plain(body, 50)}"
    if re.fullmatch(rf"{_NAME}(?:\.{_NAME})*", code):
        return f"calls {code}"
    if re.fullmatch(rf"{_NAME}(?:\.{_NAME})*\(.*\)", code, re.S):
        return f"gets what {_plain(code, 40)} returns" + "\0call_in_handler"
    return f"runs {_plain(code, 50)}"


_EVENTS = {
    "onClick": "clicking it",
    "onChange": "each change to it",
    "onInput": "each change to it",
    "onSubmit": "submitting it",
    "onKeyDown": "a key pressed in it",
    "onKeyUp": "a key let go in it",
    "onBlur": "leaving it",
    "onFocus": "moving into it",
    "onMouseEnter": "the pointer moving onto it",
    "onMouseLeave": "the pointer moving off it",
    "onDoubleClick": "a double-click on it",
}


def _describe_attr(name: str, value: str | None, component: bool) -> str:
    code = _inner(value)
    quoted = value is not None and value[:1] in "\"'"
    if name.startswith("{"):
        return f"every field of {name[1:-1].lstrip('.')} passed on as its own prop"
    if component:
        if value is None:
            return f"{name} (true)"
        return f"{name} ({_plain(code if not quoted else value, 40)})"
    if name.startswith("on") and name[2:3].isupper():
        does = _handler(value)
        if does.startswith("gets what"):  # onClick={hello()}: the call happens now, not on the click
            return f"{name} {does}"
        return f"{_EVENTS[name]} {does}" if name in _EVENTS else f"its {name[2:]} event {does}"
    if name == "key":
        return f"key {_plain(code if not quoted else value, 30)} (how React tells the items of a list apart)"
    if name in ("className", "class"):
        return f"the class {value}" if quoted else f"the class from {_plain(code, 40)}"
    if name == "value":
        return f"its value always {_plain(code if not quoted else value, 40)} (a controlled input: React sets it)"
    if name == "checked":
        return f"ticked when {_plain(code, 40)}"
    if name == "disabled":
        return "turned off" if value is None else f"turned off when {_plain(code, 40)}"
    if name == "style":
        return f"the inline style {_plain(code, 40)}"
    if name == "htmlFor":
        return f"labelling the input with id {value if quoted else code}"
    if name == "ref":
        return f"its element put in {code}.current"
    if name == "dangerouslySetInnerHTML":
        return "HTML put inside it as written (React does not escape it)"
    if value is None:
        return name
    return f"{name} {value}" if quoted else f"{name} from {_plain(code, 40)}"


def _a(tag: str) -> str:
    """'an <input> element', 'a <p> element'."""
    return ("an" if tag[:1].lower() in "aeio" else "a") + f" <{tag}> element"


def _describe_children(text: str) -> str:
    """Text and {values} written between a tag and its end, in words."""
    text = text.strip()
    if not text:
        return ""
    parts: list[str] = []
    i = 0
    buf = ""
    while i < len(text):
        if text[i] == "{":
            if buf.strip():
                parts.append(f'"{buf.strip()}"')
            buf = ""
            j = _braced(text, i)
            inner = text[i + 1:j - 1].strip()
            if not inner.startswith("/*"):
                parts.append(_expr_words(inner))
            i = j
        elif text[i] == "<":
            if buf.strip():
                parts.append(f'"{buf.strip()}"')
            buf = ""
            m = re.match(r"<([A-Za-z][\w.]*)", text[i:])
            if not m:  # an end tag or a fragment mark: nothing to say
                j = text.find(">", i)
                i = len(text) if j < 0 else j + 1
                continue
            tag = m.group(1)
            _attrs_, j, end = _attrs(text, i + len(m.group(0)))
            name = f"a <{tag}>"
            if end == ">":
                close = _closing(text, j, tag)
                if close is not None:
                    inside = _describe_children(text[j:close])
                    parts.append(f"{name} with {inside}" if inside else name)
                    i = close + len(tag) + 3
                    continue
            parts.append(name)
            i = j if j > i else len(text)
        else:
            buf += text[i]
            i += 1
    if buf.strip():
        parts.append(f'"{buf.strip()}"')
    return _join(parts, "then")


def _closing(text: str, i: int, tag: str) -> int | None:
    """Where the `</tag>` that closes the `<tag ...>` ending just before text[i] starts (same-name nesting counted)."""
    depth = 1
    for m in re.finditer(rf"<(/?){re.escape(tag)}(?=[\s>/])", text[i:]):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return i + m.start()
        else:
            end = text.find(">", i + m.end())
            if end > 0 and text[end - 1] != "/":
                depth += 1
    return None


def _expr_words(e: str) -> str:
    e = e.strip()
    if re.search(r"\.map\(", e):
        return f"one element for each item of {e.split('.map(')[0]}"
    if "&&" in e:
        return f"what follows {e.split('&&')[0].strip()} && when that is true"
    if "?" in e and ":" in e:
        return f"one of two things, depending on {e.split('?')[0].strip()}"
    return f"the value of {_plain(e, 40)}"


# ── The reader ───────────────────────────────────────────────────────────────────────────────────────────────────


class _Reader:
    def __init__(self, code: str) -> None:
        self.code = code
        self.lines = code.splitlines()
        self.setters: dict[str, str] = {}
        self.dispatchers: dict[str, str] = {}
        self.refs: set[str] = set()
        self.components: list[str] = []
        for m in re.finditer(rf"\[\s*({_NAME})\s*,\s*({_NAME})\s*\]\s*=\s*(?:React\.)?useState\b", code):
            self.setters[m.group(2)] = m.group(1)
        for m in re.finditer(rf"\[\s*({_NAME})\s*,\s*({_NAME})\s*\]\s*=\s*(?:React\.)?useReducer\(\s*({_NAME})", code):
            self.dispatchers[m.group(2)] = m.group(3)
        for m in re.finditer(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:React\.)?useRef\b", code):
            self.refs.add(m.group(1))
        self.facts_said: set[str] = set()
        self.depth = 0  # open JSX elements
        self.in_tag: tuple[str, bool] | None = None  # (tag name, is a component) of a tag still being written
        self.rows: list[dict[str, Any]] = []
        self.fallback_lines: list[int] = []

    # once per explanation
    def fact(self, key: str) -> str:
        if key in self.facts_said:
            return ""
        self.facts_said.add(key)
        return " " + FACTS[key]

    def row(self, number: int, raw: str, text: str) -> None:
        self.rows.append({"line": number, "depth": _depth_of(raw), "source": raw.strip(), "text": text})

    def read(self) -> None:
        for number, raw in enumerate(self.lines, start=1):
            s = raw.strip()
            if not s or s.startswith("//") or s.startswith("/*") or s.startswith("*") or s.startswith("{/*"):
                continue
            text = self.line(s, number)
            if text is None:
                if _STRUCTURAL.match(s) or re.fullmatch(r"</[\w.]*>[)};,]*|/?>[)};,]*|\)\s*:\s*\(|\)\s*}\s*\)?[;,]?", s):
                    self._count_tags(s)
                    continue
                text = _describe_line(raw)
                if text is None:
                    self.fallback_lines.append(number)
                    text = FALLBACK
            self.row(number, raw, text)

    # ── one line ──
    def line(self, s: str, number: int) -> str | None:
        if self.in_tag is not None:
            return self.tag_continues(s)
        for rule in (self.plain_js, self.imports, self.component, self.hooks, self.effect_end, self.setter_call, self.ref_set,
                     self.render_root, self.jsx_return, self.jsx_line):
            text = rule(s, number)
            if text is not None:
                return text
        if self.depth > 0 and not _JS_START.match(s) and not s.endswith(";") and not re.search(r"[=(]\s*$", s) \
                and not s.startswith(("}", ")", "<", "{")):
            return f'The text "{_plain(s, 50)}"' + ("" if "{" not in s else f": {_describe_children(s)}") + "."
        return None

    def plain_js(self, s: str, number: int) -> str | None:
        m = re.fullmatch(r"(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*([\[{])", s)
        if m:
            return f"Makes {m.group(1)}, " + ("a list" if m.group(2) == "[" else "an object") + " written out below."
        m = re.fullmatch(r"{\s*(\w+\s*:.*?)\s*},?", s)
        if m and self.depth == 0:
            fields = [f.strip() for f in re.split(r",\s*(?=\w+\s*:)", m.group(1))]
            return "An object: " + _join([f.replace(":", " is", 1) for f in fields]) + "."
        if re.fullmatch(r"try\s*{", s):
            return "Tries the lines below; if one of them throws, the catch runs instead of the rest."
        m = re.fullmatch(r"}?\s*catch\s*(?:\(\s*(\w+)\s*\))?\s*{", s)
        if m:
            return "If the try block threw, runs this" + (f", with the error as {m.group(1)}." if m.group(1) else ".")
        if re.fullmatch(r"}?\s*finally\s*{", s):
            return "Runs this last whether or not anything threw."
        m = re.match(r"throw\s+(?:new\s+)?(\w+)\((.*)\);?$", s)
        if m:
            return f"Stops here by throwing a {m.group(1)}" + (f": {_plain(m.group(2), 50)}." if m.group(2) else ".")
        m = re.match(r"(?:const|let)\s+(\w+)\s*=\s*await\s+(.+?);?$", s)
        if m:
            return f"Waits for {_plain(m.group(2), 50)} to finish and keeps its result in {m.group(1)}."
        m = re.match(r"await\s+(.+?);?$", s)
        if m:
            return f"Waits for {_plain(m.group(1), 50)} to finish."
        m = re.match(r"export\s+default\s+(<.*?)\s*;?$", s)
        if m:
            return "The file's default export is this element itself: " + _describe_children(m.group(1)) + "."
        if re.fullmatch(r"export\s+default\s*\(", s):
            return "The file's default export is the element written below."
        return None

    def imports(self, s: str, number: int) -> str | None:
        m = re.match(r'import\s+(.+?)\s+from\s+["\'](react(?:-dom)?(?:/[\w-]+)?)["\']', s)
        if not m:
            return None
        names = re.findall(rf"\b{_NAME}\b", m.group(1).replace(" as ", " "))
        names = [n for n in names if n not in ("type",)]
        what = {"react": "React", "react-dom/client": "React DOM", "react-dom": "React DOM"}.get(m.group(2), m.group(2))
        if "createRoot" in names:
            return f"Brings in {_join(names)} from {what}: createRoot puts a component on the page."
        hooks = [n for n in names if n.startswith("use")]
        if hooks:
            return f"Brings in {_join(names)} from {what}: functions starting with use are hooks, which give a " \
                   "component memory and effects."
        return f"Brings in {_join(names)} from {what}."

    def component(self, s: str, number: int) -> str | None:
        m = re.match(rf"(export\s+default\s+)?(?:export\s+)?function\s+([A-Z][\w$]*)\s*\((.*?)\)\s*{{?\s*$", s)
        arrow = None
        if not m:
            arrow = re.match(rf"(export\s+)?(?:const|let)\s+([A-Z][\w$]*)\s*=\s*(?:\((.*?)\)|({_NAME}))\s*=>\s*([({{]?)\s*$", s)
        if not m and not arrow:
            m2 = re.match(rf"export\s+default\s+({_NAME});?$", s)
            if m2:
                return f"Makes {m2.group(1)} the component this file shows (its default export)."
            return None
        if m:
            default, name, params = bool(m.group(1)), m.group(2), m.group(3)
        else:
            default, name = False, arrow.group(2)
            params = arrow.group(3) if arrow.group(3) is not None else arrow.group(4)
        self.components.append(name)
        props = ""
        params = (params or "").strip()
        if params.startswith("{"):
            got = [p.split("=")[0].split(":")[0].strip() for p in params.strip("{} ").split(",") if p.strip()]
            props = f" It takes the props {_join(got)}." if got else ""
        elif params:
            props = f" Its props arrive together as {params}."
        shown = " This is the component the file shows (export default)." if default else ""
        return f"Defines the component {name}: a function React calls to draw it.{props}{shown}"

    def hooks(self, s: str, number: int) -> str | None:
        m = re.match(rf"(?:const|let)\s+\[\s*({_NAME})\s*,\s*({_NAME})\s*\]\s*=\s*(?:React\.)?useState(?:<[^>]*>)?\((.*)\);?$", s)
        if m:
            name, setter, init = m.group(1), m.group(2), m.group(3).strip()
            start = "nothing" if not init else _plain(init, 40)
            if re.match(r"\(\s*\)\s*=>", init):
                start = f"what {_plain(init, 40)} works out (once, on the first draw)"
            return (f"Gives the component a piece of state, {name}, starting at {start}. Calling {setter}(...) "
                    "changes it and draws the component again.")
        m = re.match(rf"(?:const|let)\s+\[\s*({_NAME})\s*,\s*({_NAME})\s*\]\s*=\s*(?:React\.)?useReducer\(\s*({_NAME})\s*,\s*(.*?)\)?\);?$", s)
        if m:
            return (f"State in {m.group(1)}, starting at {_plain(m.group(4), 40)} and changed only by the reducer "
                    f"{m.group(3)}.{self.fact('reducer')}")
        m = re.match(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:React\.)?useRef(?:<[^>]*>)?\((.*)\);?$", s)
        if m:
            start = m.group(2).strip() or "undefined"
            return (f"A box, {m.group(1)}.current, starting at {_plain(start, 30)}, that keeps its value from one "
                    f"draw to the next.{self.fact('ref')}")
        m = re.match(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:React\.)?useMemo\(", s)
        if m:
            return f"{m.group(1)}: a value React keeps between draws.{self.fact('memo')}"
        m = re.match(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:React\.)?useCallback\(", s)
        if m:
            return (f"{m.group(1)}: the same function from one draw to the next, made again only when something in "
                    "its list changed.")
        m = re.match(rf"(?:const|let)\s+({_NAME}|{{[^}}]*}})\s*=\s*(?:React\.)?useContext\(\s*({_NAME})\s*\)", s)
        if m:
            return f"Reads the value of the nearest {m.group(2)} provider above this component into {m.group(1)}."
        m = re.match(r"(?:React\.)?(useEffect|useLayoutEffect)\(\s*(?:async\s*)?\(\s*\)\s*=>\s*(.*)$", s)
        if m:
            kind, rest = m.group(1), m.group(2)
            when = "after React has drawn the component on the page" if kind == "useEffect" else \
                "after React has drawn the component but before the browser paints it"
            deps = self.effect_deps(number, rest)
            return f"An effect: code run {when}, not while drawing it.{self.deps_words(deps, 'effect')}"
        m = re.match(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:React\.)?createContext\((.*)\);?$", s)
        if m:
            return (f"Makes a context, {m.group(1)}: a value a component can read with useContext without it "
                    f"being passed down as props. Its default is {_plain(m.group(2) or 'undefined', 30)}.")
        if re.match(r"return\s*\(\s*\)\s*=>|return\s+function\b", s):
            return f"The effect's cleanup.{self.fact('cleanup')}"
        return None

    def effect_deps(self, number: int, rest: str) -> str | None:
        """The dependency list of the effect that starts on line `number`: "" for none, "[]" or "[a, b]"."""
        one = re.search(r",\s*(\[[^\]]*\])\s*\)\s*;?\s*$", rest)
        if one:
            return one.group(1)
        if re.search(r"\)\s*;?\s*$", rest) and not rest.rstrip().endswith("{"):
            return ""
        indent = len(self.lines[number - 1]) - len(self.lines[number - 1].lstrip())
        for later in self.lines[number:]:
            if later.strip() and len(later) - len(later.lstrip()) == indent:
                m = re.match(r"\s*}\s*(?:,\s*(\[[^\]]*\]))?\s*\)\s*;?\s*$", later)
                return (m.group(1) or "") if m else None
        return None

    def deps_words(self, deps: str | None, what: str) -> str:
        if deps is None:
            return ""
        if deps == "":
            return self.fact("effect_every")
        if re.fullmatch(r"\[\s*\]", deps):
            return self.fact("effect_once")
        names = [d.strip() for d in deps.strip("[]").split(",") if d.strip()]
        said = self.fact("effect_deps")
        return f" Its list is {_join(names, 'and')}." + said

    def effect_end(self, s: str, number: int) -> str | None:
        m = re.fullmatch(r"}\s*,\s*(\[[^\]]*\])\s*\)\s*;?", s)
        if not m:
            return None
        deps = m.group(1)
        if re.fullmatch(r"\[\s*\]", deps):
            return "Ends it, with an empty list: nothing it depends on, so it is not run again."
        return f"Ends it, with the list {deps}: what React compares after each draw."

    def setter_call(self, s: str, number: int) -> str | None:
        m = re.match(rf"(?:return\s+)?({_NAME})\((.*)\);?$", s)
        if not m:
            return None
        fn, arg = m.group(1), m.group(2).strip()
        if fn in self.setters:
            name = self.setters[fn]
            if re.match(rf"\(?\s*{_NAME}\s*\)?\s*=>", arg):
                return (f"Asks React to draw again with {name} worked out from its latest value by "
                        f"{_plain(arg, 40)}.{self.fact('updater')}")
            return f"Asks React to draw again with {name} set to {_plain(arg, 40)}.{self.fact('snapshot')}"
        if fn in self.dispatchers:
            return (f"Sends {_plain(arg, 40)} to the reducer {self.dispatchers[fn]}; the component is drawn again "
                    "with the state it returns.")
        return None

    def ref_set(self, s: str, number: int) -> str | None:
        m = re.match(rf"({_NAME})\.current\s*(=|\+=|-=|\+\+|--)\s*(.*?);?$", s)
        if m and m.group(1) in self.refs:
            return f"Changes {m.group(1)}.current; the component is not drawn again for it."
        return None

    def render_root(self, s: str, number: int) -> str | None:
        m = re.search(r"createRoot\((.+?)\)\.render\(\s*<\s*([\w.]+)", s)
        if m:
            where = m.group(1)
            idm = re.search(r"getElementById\(\s*[\"'](.+?)[\"']\s*\)", where)
            place = f"the element with id {idm.group(1)}" if idm else _plain(where, 40)
            return f"Puts the component {m.group(2)} on the page, inside {place}."
        m = re.match(rf"(?:const|let)\s+({_NAME})\s*=\s*(?:ReactDOM\.)?createRoot\(", s)
        if m:
            return f"Makes {m.group(1)}, a React root: the place on the page React draws into."
        return None

    def jsx_return(self, s: str, number: int) -> str | None:
        if s in ("return (", "return(") or re.fullmatch(r"return\s*\(\s*", s):
            return "Returns what the component shows, written as JSX (HTML-like tags in JavaScript):"
        if re.fullmatch(r"return\s+null\s*;?", s):
            return "Shows nothing here."
        m = re.match(r"return\s+(<.*)$", s)
        if m:
            inner = self.jsx_line(m.group(1), number) or ""
            return "Returns what the component shows: " + (inner[0].lower() + inner[1:] if inner else "JSX.")
        return None

    # ── JSX ──
    def _count_tags(self, s: str) -> None:
        opened = 0
        for m in re.finditer(r"<(/?)([A-Za-z][\w.]*)?(?=[\s/>]|$)", s):
            if m.group(1):
                opened -= 1
            else:
                end = re.compile(r"/>|>").search(s, m.end())
                selfclose = end is not None and end.group(0) == "/>" and not re.search(r"<[A-Za-z>]", s[m.end():end.start()])
                if not selfclose:
                    opened += 1
        opened -= s.count("</>")
        opened += len(re.findall(r"<>", s))
        self.depth = max(0, self.depth + opened)

    def jsx_line(self, s: str, number: int) -> str | None:
        body = s.rstrip(";")
        if body.startswith("<>"):
            self.depth += 1
            return "A fragment: groups what follows without adding an element to the page."
        if body.startswith("</"):
            return None
        if body.startswith("<") and re.match(r"<[A-Za-z]", body):
            return self.element(body)
        if body.startswith("{"):
            return self.expression(body)
        if self.depth > 0 and body.startswith(")") and ":" in body and body.rstrip().endswith("("):
            return "Otherwise, it shows this:"
        if re.fullmatch(r"\)\s*:\s*(<.*)", body):
            return "Otherwise it shows " + _describe_children(re.fullmatch(r"\)\s*:\s*(<.*)", body).group(1)) + "."
        return None

    def element(self, body: str) -> str:
        m = re.match(r"<([A-Za-z][\w.]*)", body)
        tag = m.group(1)
        component = tag[0].isupper() or "." in tag
        attrs, i, end = _attrs(body, m.end())
        what = f"the component {tag}" if component else _a(tag)
        said = self._attr_words(attrs, component)
        if end == "":
            self.in_tag = (tag, component)
            self.depth += 1
            return f"Starts {what}" + (f"{said}" if said else "") + "; more of the tag follows below."
        if end == "/>":
            rest = body[i:].strip()
            if rest and rest not in (")", ")}", "))}", "}"):
                self._count_tags(rest)
            return f"Draws {what}{said}."
        # `>`: children follow, on this line (maybe with the end tag) or on the lines below
        rest = body[i:]
        close = re.search(rf"</{re.escape(tag)}>", rest)
        head = f"{what[0].upper()}{what[1:]}{said}"
        if close:
            inside = _describe_children(rest[:close.start()])
            after = rest[close.end():].strip()
            if after and after not in (")", ")}", "))}", "}", ");"):
                self._count_tags(after)
            return head + (f". It shows {inside}." if inside else ", empty.")
        self.depth += 1
        inside = _describe_children(rest)
        self._count_tags(rest)
        return head + (f". It shows {inside}, and more below." if inside else ". What it holds follows.")

    def _attr_words(self, attrs: list[tuple[str, str | None]], component: bool) -> str:
        if not attrs:
            return ""
        said = []
        for n, v in attrs:
            words = _describe_attr(n, v, component)
            if "\0" in words:
                words, key = words.split("\0")
                if key not in self.facts_said:
                    why = self.fact(key).strip().rstrip(".")
                    words += " (" + why[0].lower() + why[1:] + ")"
            said.append(words)
        if component:
            return ", passing " + ("the prop " if len(said) == 1 else "the props ") + _join(said)
        return ": " + "; ".join(said)

    def tag_continues(self, s: str) -> str | None:
        tag, component = self.in_tag
        if s in (">", "/>") or re.fullmatch(r"/?>[)};,]*", s):
            if s.startswith("/>"):
                self.depth = max(0, self.depth - 1)
            self.in_tag = None
            return None
        attrs, i, end = _attrs(s, 0)
        if end:
            self.in_tag = None
            if end == "/>":
                self.depth = max(0, self.depth - 1)
        if not attrs:
            return None if end else FALLBACK
        said = self._attr_words(attrs, component)
        who = f"{tag}" if component else f"<{tag}>"
        text = f"More of {who}{said}."
        if end == ">":
            inside = _describe_children(s[i:])
            if inside:
                text += f" It shows {inside}."
        return text

    def expression(self, body: str) -> str:
        j = _braced(body, 0)
        inner = body[1:j - 1].strip() if j <= len(body) and body[j - 1:j] == "}" else body[1:].strip()
        m = re.match(rf"([\w$.\[\]()?]+?)\.map\(\s*\(?\s*({_NAME})?(?:\s*,\s*({_NAME}))?\s*\)?\s*=>\s*(.*)$", inner)
        if m:
            source, item = m.group(1), m.group(2) or "item"
            rest = m.group(4).strip()
            self._count_tags(rest)
            if rest.startswith("<"):
                return (f"For each {item} in {source}, draws " + _describe_children(rest).replace("a <", "a <", 1)
                        + ": one element per item.")
            return f"For each {item} in {source}, draws what follows: one element per item."
        if "&&" in inner:
            cond, after = inner.split("&&", 1)
            cond = cond.strip()
            self._count_tags(after)
            show = _describe_children(after.strip().lstrip("(").strip()) or "what follows"
            zero = ""
            if re.search(r"(?:\.length|\b(?:count|total|num\w*|qty|n|size|amount|items?)\b)$", cond, re.I):
                zero = self.fact("and_zero")
            return f"Shows {show} only when {_plain(cond, 40)} is true.{zero}"
        m = re.match(r"(.+?)\s*\?\s*(.*)$", inner, re.S)
        if m and ":" in inner or (m and m.group(2).rstrip().endswith("(")):
            cond = m.group(1).strip()
            self._count_tags(m.group(2))
            parts = re.split(r"\s:\s", m.group(2), maxsplit=1)
            if len(parts) == 2 and parts[0].strip() and not parts[0].strip().endswith("("):
                return (f"When {_plain(cond, 40)} is true it shows {_describe_children(parts[0].strip().strip('()'))}, "
                        f"otherwise {_describe_children(parts[1].strip().strip('()'))}.")
            return f"When {_plain(cond, 40)} is true it shows this:"
        if not inner:
            return FALLBACK
        return f"Shows {_expr_words(inner)} as text."


def explain_jsx(code: str, run: bool = True) -> dict[str, Any]:
    """The reader's answer for React code: the same shape as explain_js (ok, summary, lines, output_notes, error_note)."""
    if not (code or "").strip():
        return {"ok": False, "summary": "There's nothing in the editor yet.", "lines": [], "output_notes": []}
    reader = _Reader(code)
    reader.read()
    comps = reader.components
    if comps:
        summary = f"This is React: it defines the component{'s' if len(set(comps)) > 1 else ''} {_join(comps)}. " \
                  "Here's what each line does, the JSX included:"
    else:
        summary = "This is React. Here's what each line does, the JSX included:"
    notes: list[str] = []
    error_note = None
    if run:
        notes, error_note = _run_notes(code)
    return {"ok": True, "summary": summary, "lines": reader.rows, "output_notes": notes, "error_note": error_note}


def read_rows(code: str) -> tuple[list[dict[str, Any]], list[int]]:
    """(rows, the line numbers that got FALLBACK): what the coverage test counts."""
    reader = _Reader(code)
    reader.read()
    return reader.rows, reader.fallback_lines


#: The runner's probe for the output note: the logs and what the component put on the page, both.
NOTE_PROBE = "return JSON.stringify({ logs, html: html() });"


def _run_notes(code: str) -> tuple[list[str], str | None]:
    import json

    from code_coach.react.runner import run_program

    try:
        out, err, status = run_program(code, timeout=20, probe=NOTE_PROBE)
    except Exception as exc:  # never fail the explanation over the run
        return [f"It could not be run here: {exc}"], None
    if status != 0:
        if "could not run" in err or "is not in web/node_modules" in err or "Chrome" in err:
            return [f"It could not be run here: {err.strip()}"], None
        return [], "It stopped with an error: " + " ".join(err.split())[:300]
    try:
        got = json.loads(out)
    except ValueError:
        return [], None
    notes = [f"It printed: {line}" for line in got.get("logs", [])[:6]]
    html = (got.get("html") or "").strip()
    if html:
        notes.append(f"On the page it shows: {_plain(html, 200)}")
    elif not notes:
        notes.append("It shows nothing on the page.")
    return notes, None
