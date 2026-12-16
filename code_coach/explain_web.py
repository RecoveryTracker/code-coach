"""Explain HTML and CSS in plain words, piece by piece.

Built 2026-12-16 for the Styles mode ("Read it"): the quizzes show markup and
a stylesheet and ask what the browser makes of them, and a learner who does not
yet read HTML and CSS had nothing to go on before answering. These readers say
what each tag, attribute, selector and declaration MEANS - the vocabulary - and
never what the browser will compute from it: that is the question, and the
quiz's own "why" answers it afterwards. So the HTML reader never says how the
parser repairs markup, and the CSS reader never says which rule wins.

Rows are `{source, text, depth}`: `source` is the piece of code (a tag, a text
run, a rule, a declaration), `depth` how deeply it is nested, `text` the
explanation. A piece nobody describes still gets a row that says what kind of
thing it is, never a guess.
"""

from __future__ import annotations

import re

# -- HTML ----------------------------------------------------------------------

#: Element name -> what it is. Definitions only: nothing about where the
#: parser lets it sit, which is what the parser questions ask.
ELEMENTS: dict[str, str] = {
    "html": "the root of the whole page",
    "head": "the page's head: information about the page, not shown",
    "body": "the page's body: everything that is shown",
    "div": "a div: a plain box with no meaning of its own, used to group things (a block element)",
    "span": "a span: a plain piece of inline content with no meaning of its own, used to style a bit of text",
    "p": "a paragraph (p)",
    "section": "a section: a themed part of a page, usually with its own heading (a block element)",
    "ul": "an unordered list (ul): a bulleted list whose items are li elements",
    "ol": "an ordered list (ol): a numbered list whose items are li elements",
    "li": "a list item (li)",
    "table": "a table",
    "thead": "a table's header group (thead)",
    "tbody": "a table body (tbody): a group of rows",
    "tr": "a table row (tr)",
    "td": "a table cell (td)",
    "th": "a table header cell (th)",
    "a": "a link (a, for 'anchor')",
    "pre": "preformatted text (pre)",
    "b": "a b element: text to draw attention to, traditionally bold",
    "strong": "a strong element: text that is important",
    "em": "an em element: text with stress emphasis",
    "i": "an i element: text in an alternative voice, traditionally italic",
    "h1": "a top-level heading (h1)",
    "h2": "a second-level heading (h2)",
    "h3": "a third-level heading (h3)",
    "input": "an input: a form control the user types into or clicks (it has no closing tag)",
    "button": "a button",
    "img": "an image (img; it has no closing tag)",
    "br": "a line break (br; it has no closing tag)",
    "label": "a label for a form control",
    "form": "a form",
    "nav": "a block of navigation links (nav)",
    "header": "a header for the page or a section",
    "footer": "a footer for the page or a section",
    "main": "the page's main content",
    "article": "an article: a self-contained piece of content",
    "code": "a piece of code (code)",
}

#: Attribute name -> what it does.
ATTRIBUTES: dict[str, str] = {
    "id": "gives the element a name that should be unique on the page; CSS picks it with #",
    "class": "puts the element in one or more classes (separated by spaces); CSS picks a class with .",
    "style": "CSS written straight on the element",
    "href": "where the link goes",
    "type": "which kind of input it is",
    "src": "where the content is loaded from",
    "alt": "text that stands in for the image",
    "name": "the name the value is sent under",
    "value": "the starting value",
}

ENTITIES: dict[str, str] = {
    "&lt;": "<",
    "&gt;": ">",
    "&amp;": "&",
    "&quot;": '"',
    "&#39;": "'",
    "&apos;": "'",
    "&nbsp;": "a space that never breaks a line",
}

_TAG = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*?)(/?)>")
_ATTR = re.compile(r"([A-Za-z_:][-A-Za-z0-9_:.]*)(?:\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s\"'>]+))?")
_VOID = {"input", "img", "br", "hr", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr"}


def _element(name: str) -> str:
    # A name written with capitals is described as written: how the browser
    # spells it back is a quiz question ("Tags shouted in capitals").
    if name != name.lower():
        return f"a {name} element"
    known = ELEMENTS.get(name.lower())
    return known if known else f"a {name} element"


def _attribute(name: str, value: str | None) -> str:
    low = name.lower()
    if value is None:
        return f"{name} is switched on (written with no value)"
    if low == "class":
        names = value.split()
        if len(names) == 1:
            return f'class="{value}": it is in the class {names[0]} (CSS picks it with .{names[0]})'
        listed = ", ".join(names[:-1]) + " and " + names[-1]
        return f'class="{value}": it is in {len(names)} classes, {listed} (CSS picks each with a dot: ' + \
            ", ".join("." + n for n in names) + ")"
    if low == "id":
        return f'id="{value}": its id is {value} (CSS picks it with #{value})'
    if low == "style":
        decls = [_declaration(p, v) for p, v in _declarations(value)]
        inner = "; ".join(d.rstrip(".") for d in decls if d)
        return f'style="{value}": CSS written straight on the element' + (f" - {inner}" if inner else "")
    if low == "href" and value == "#":
        return 'href="#": the link goes to the top of this same page'
    if low == "type" and value == "text":
        return 'type="text": a one-line text box'
    meaning = ATTRIBUTES.get(low)
    return f'{name}="{value}": ' + (meaning if meaning else "an attribute of the element")


def _text(run: str) -> str:
    shown = run
    notes = []
    for ent, meaning in ENTITIES.items():
        if ent in run:
            notes.append(f"{ent} is how you write {meaning}" if len(meaning) == 1 else f"{ent} is {meaning}")
    for num in sorted(set(re.findall(r"&#\d+;", run))):
        if num not in ENTITIES:
            notes.append(f"{num} is the character with that number")
    text = f'The text "{shown.strip()}".'
    if re.search(r" {2,}", run):
        text += " It has several spaces in a row."
    if notes:
        text += " " + "; ".join(notes) + " (a character reference, because the character itself means something in HTML)."
    return text


def html_rows(code: str) -> list[dict]:
    """One row per tag and per run of text, nested by how deep it sits."""
    rows: list[dict] = []
    depth = 0
    pos = 0
    for m in _TAG.finditer(code):
        if m.start() > pos:
            run = code[pos:m.start()]
            if run.strip():
                rows.append({"source": run.strip(), "depth": depth, "text": _text(run)})
        closing, name, attrs, slash = m.group(1), m.group(2), m.group(3), m.group(4)
        source = m.group(0)
        if closing:
            depth = max(0, depth - 1)
            what = _element(name)
            rows.append({"source": source, "depth": depth, "text": f"The closing tag of {what.split(':')[0]}."})
        else:
            parts = [f"Opens {_element(name)}."]
            if name != name.lower():
                parts.append("The tag name is written in capitals.")
            for am in _ATTR.finditer(attrs):
                raw = am.group(2)
                value = raw[1:-1] if raw and raw[0] in "\"'" else raw
                parts.append(_attribute(am.group(1), value) + ".")
            if slash:
                parts.append("The tag is written with a slash before the >.")
            rows.append({"source": source, "depth": depth, "text": " ".join(parts)})
            # Indented by how the tags are WRITTEN: every start tag of an
            # element that can have content opens a level. That is not always
            # the tree the parser builds (the parser questions are about the
            # difference), and the screen says so above the rows.
            if name.lower() not in _VOID:
                depth += 1
        pos = m.end()
    if pos < len(code) and code[pos:].strip():
        rows.append({"source": code[pos:].strip(), "depth": depth, "text": _text(code[pos:])})
    return rows


# -- CSS -----------------------------------------------------------------------

#: Property -> what it sets.
PROPERTIES: dict[str, str] = {
    "color": "the colour of the text",
    "background": "the background (a shorthand: colour, image and more at once)",
    "background-color": "the background colour",
    "width": "the width",
    "height": "the height",
    "padding": "the padding: space inside the border, around the content (a shorthand for all four sides)",
    "padding-top": "the padding above the content",
    "padding-left": "the padding left of the content",
    "margin": "the margin: space outside the border, between this box and its neighbours (a shorthand for all four sides)",
    "border": "the border (a shorthand: its width, style and colour at once)",
    "box-sizing": "what width and height measure",
    "display": "how the box is laid out, and how it lays out its children",
    "flex": "how a flex item grows and shrinks to share the row (a shorthand)",
    "position": "how the box is positioned",
    "z-index": "the stacking order: which box is drawn on top where they overlap",
    "font-size": "the size of the text",
    "font-weight": "how bold the text is",
    "line-height": "the height of each line of text",
    "transform": "a transformation (move, turn, scale) applied when it is drawn",
    "white-space": "how spaces and line breaks in the text are handled",
}

COLORS = {"red", "green", "blue", "black", "white", "purple", "orange", "gray", "grey", "yellow"}

_VALUE_NOTES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"^-?\d+(\.\d+)?px$"), "{v}: pixels"),
    (re.compile(r"^-?\d+(\.\d+)?em$"), "{v}: times the font size (em)"),
    (re.compile(r"^-?\d+(\.\d+)?rem$"), "{v}: times the root element's font size (rem, 'root em')"),
    (re.compile(r"^-?\d+(\.\d+)?%$"), "{v}: a percentage of something else"),
    (re.compile(r"^#[0-9a-fA-F]{3,8}$"), "{v}: a colour written in hexadecimal"),
]

_KEYWORDS = {
    "solid": "solid: a plain line",
    "dashed": "dashed: a dashed line",
    "flex": "flex: a flex container - its children are laid out in a row (flex items)",
    "block": "block: a block box, on a line of its own",
    "inline": "inline: an inline box, flowing with the text",
    "none": "none",
    "absolute": "absolute: taken out of the normal flow and placed by top/left/right/bottom",
    "relative": "relative: stays in the normal flow and can be nudged from there",
    "border-box": "border-box: width and height include the padding and border",
    "content-box": "content-box: width and height are the content only",
    "auto": "auto: the browser works it out",
}


def _declarations(block: str) -> list[tuple[str, str]]:
    out = []
    for part in block.split(";"):
        if ":" in part:
            prop, value = part.split(":", 1)
            if prop.strip():
                out.append((prop.strip(), value.strip()))
    return out


def _value(v: str) -> str:
    for pat, note in _VALUE_NOTES:
        if pat.match(v):
            return note.format(v=v)
    if v in COLORS:
        return f"{v}: a colour by name"
    if v in _KEYWORDS:
        return _KEYWORDS[v]
    if v.isdigit():
        return f"{v}: a plain number"
    m = re.match(r"^translateX\((.+)\)$", v)
    if m:
        return f"{v}: move it sideways by {m.group(1)}"
    return ""


def _declaration(prop: str, value: str, lead: bool = False) -> str:
    """What one declaration does. `lead`: start with "Sets ..." (the row
    already shows the declaration); else name it first, for prose."""
    important = "!important" in value
    value = value.replace("!important", "").strip()
    meaning = PROPERTIES.get(prop.lower())
    what = meaning if meaning else f"the {prop} property"
    head = f"Sets {what}" if lead else f"{prop}: {value} sets {what}"
    words = value.split()
    notes = [n for n in (_value(w) for w in words) if n]
    if prop == "padding" and len(words) == 1:
        notes.insert(0, "one value means all four sides get it")
    if prop == "margin" and len(words) == 2:
        notes.insert(0, "two values mean top and bottom get the first, left and right the second")
    if prop == "border" and len(words) == 3:
        notes.insert(0, f"width {words[0]}, style {words[1]}, colour {words[2]}")
    if prop == "flex" and value == "1":
        notes = ["flex: 1 means every item with it takes an equal share of the free space"]
    text = head
    if notes:
        text += " (" + "; ".join(notes) + ")"
    if important:
        text += ". It is marked !important, which lifts it above ordinary declarations"
    return text + "."


def _simple(compound: str) -> str:
    """One compound selector (no spaces): what an element must be to match."""
    if compound == "*":
        return "every element"
    m = re.match(r"^:where\((.+)\)$", compound)
    if m:
        return f"what {m.group(1)} picks, wrapped in :where()"
    tag = re.match(r"^[A-Za-z][A-Za-z0-9]*", compound)
    rest = compound[tag.end():] if tag else compound
    bits = []
    for cls, ident, attr, pseudo in re.findall(r"\.([-\w]+)|#([-\w]+)|\[([^\]]+)\]|:([-\w]+)", rest):
        if cls:
            bits.append(f"class {cls}")
        elif ident:
            bits.append(f"id {ident}")
        elif attr:
            bits.append(f"the attribute {attr}")
        else:
            bits.append(f"the state :{pseudo}")
    noun = f"<{tag.group(0)}> element" if tag else "element"
    if not bits:
        return f"every {noun}"
    joined = " and ".join(bits) if len(bits) <= 2 else ", ".join(bits[:-1]) + " and " + bits[-1]
    return f"every {noun} with {joined}"


def _selector(sel: str) -> str:
    sel = sel.strip()
    if "," in sel:
        return "; and also ".join(_selector(s) for s in sel.split(","))
    if " > " in sel:
        parent, child = sel.rsplit(" > ", 1)
        return f"{_simple(child.strip())} that is a direct child of {_selector(parent).replace('every ', 'an ', 1)}"
    parts = sel.split()
    if len(parts) > 1:
        last = _simple(parts[-1])
        outer = " inside ".join(_simple(p).replace("every ", "a ", 1) for p in reversed(parts[:-1]))
        return f"{last} that sits somewhere inside {outer}"
    return _simple(sel)


def css_rows(code: str) -> list[dict]:
    """One row per rule (its selector) and one per declaration inside it."""
    rows: list[dict] = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", code):
        selector = m.group(1).strip()
        rows.append({
            "source": selector + " { ... }",
            "depth": 0,
            "text": f"A rule. Its selector, {selector}, picks {_selector(selector)}.",
        })
        for prop, value in _declarations(m.group(2)):
            rows.append({"source": f"{prop}: {value};", "depth": 1, "text": _declaration(prop, value, lead=True)})
    return rows


def explain_web(html: str, css: str) -> dict:
    """Both halves of a page, for the Styles screen."""
    return {"html": html_rows(html), "css": css_rows(css) if css.strip() else []}
