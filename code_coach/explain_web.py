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
    "meta": "a meta element: information about the page for the browser (it has no closing tag)",
    "title": "the page's title, shown on the browser tab",
    "style": "a style element: the page's CSS goes inside it",
    "select": "a select: a drop-down menu of choices, each one an option",
    "option": "an option: one choice in a select",
    "textarea": "a textarea: a text box for more than one line",
    "fieldset": "a fieldset: a group of related form controls",
    "legend": "a legend: the caption of a fieldset",
    "figure": "a figure: a picture (or diagram, or code) with its caption",
    "figcaption": "a figcaption: the caption of a figure",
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
    "value": "the value that is sent when the form is submitted",
    "lang": "the language the page is written in, so a screen reader pronounces it right",
    "charset": "which character encoding the page uses",
    "content": "the value of this piece of page information",
    "for": "the id of the form control this label belongs to: clicking the label focuses that control",
    "required": "the form will not submit while this is empty",
    "selected": "this option is the one chosen when the page opens",
    "checked": "this box starts ticked",
    "rows": "how many lines tall the box is",
    "width": "the width in pixels (so the page keeps room for it while it loads)",
    "height": "the height in pixels (so the page keeps room for it while it loads)",
    "scope": "whether this header cell heads its column (col) or its row (row)",
    "aria-describedby": "the id of the element that describes this one; a screen reader reads it out with it",
}

#: type="..." on an input or button -> what it makes.
INPUT_TYPES: dict[str, str] = {
    "text": "a one-line text box",
    "email": "a text box for an email address (phones show an @ keyboard, and the browser checks the shape)",
    "submit": "a button that submits the form",
    "radio": "a radio button: of all the radios with the same name, only one can be chosen",
    "checkbox": "a checkbox: on or off",
    "password": "a text box that hides what is typed",
    "number": "a box for a number",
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
    if low == "href" and value.startswith("#"):
        return f'href="{value}": the link goes to the element with id {value[1:]} on this same page'
    if low == "href" and value.startswith("/"):
        return f'href="{value}": the link goes to the page {value} on this same site'
    if low == "name" and value == "viewport":
        return 'name="viewport": this meta is about the viewport, the visible area on a phone'
    if low == "content" and "width=device-width" in value:
        return (f'content="{value}": make the page as wide as the device and start unzoomed, '
                "so a phone does not shrink a desktop-sized page")
    if low == "charset" and value.lower() == "utf-8":
        return 'charset="utf-8": the page is UTF-8, which can hold every language\'s characters'
    if low == "scope" and value in ("col", "row"):
        return f'scope="{value}": this header cell heads its ' + ("column" if value == "col" else "row")
    if low == "lang" and value == "en":
        return 'lang="en": the page is in English'
    if low == "type" and value in INPUT_TYPES:
        return f'type="{value}": {INPUT_TYPES[value]}'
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


_SPECIAL = re.compile(r"<!--.*?-->|<!doctype[^>]*>", re.I | re.S)


def html_rows(code: str) -> list[dict]:
    """One row per tag and per run of text, nested by how deep it sits."""
    rows: list[dict] = []
    depth = 0
    pos = 0
    pieces = sorted(list(_TAG.finditer(code)) + list(_SPECIAL.finditer(code)), key=lambda m: m.start())
    for m in pieces:
        if m.start() < pos:
            continue
        if m.re is _SPECIAL:
            if m.start() > pos and code[pos:m.start()].strip():
                rows.append({"source": code[pos:m.start()].strip(), "depth": depth, "text": _text(code[pos:m.start()])})
            if m.group(0).startswith("<!--"):
                text = "A comment: notes for people reading the code. The browser shows nothing for it."
            else:
                text = ("The doctype: it tells the browser this is a modern HTML page. It goes first, "
                        "before everything else.")
            rows.append({"source": m.group(0), "depth": depth, "text": text})
            pos = m.end()
            continue
        if m.start() > pos:
            run = code[pos:m.start()]
            if run.strip():
                rows.append({"source": run.strip(), "depth": depth, "text": _text(run)})
        closing, name, attrs, slash = m.group(1), m.group(2), m.group(3), m.group(4)
        source = m.group(0)
        if closing:
            depth = max(0, depth - 1)
            rows.append({"source": source, "depth": depth, "text": f"Closes the <{name}>."})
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
    "max-width": "the most the width may be: it can be narrower, never wider",
    "padding": "the padding: space inside the border, around the content (a shorthand for all four sides)",
    "padding-top": "the padding above the content",
    "padding-left": "the padding left of the content",
    "padding-inline": "the padding at the start and end of the line - left and right in English",
    "margin": "the margin: space outside the border, between this box and its neighbours (a shorthand for all four sides)",
    "margin-inline": "the margin at the start and end of the line - left and right in English",
    "border": "the border (a shorthand: its width, style and colour at once)",
    "border-radius": "how round the corners are",
    "box-shadow": "a shadow drawn behind the box",
    "box-sizing": "what width and height measure",
    "display": "how the box is laid out, and how it lays out its children",
    "flex": "how a flex item grows and shrinks to share the row (a shorthand)",
    "justify-content": "how a flex or grid container spreads its children along the main direction (across, for a row)",
    "align-items": "how a flex or grid container lines its children up in the other direction (up and down, for a row)",
    "gap": "the space between the children of a flex or grid container (never outside them)",
    "grid-template-columns": "the columns of a grid container: one size per column",
    "position": "how the box is positioned",
    "top": "how far from the top it is placed (for a positioned box)",
    "z-index": "the stacking order: which box is drawn on top where they overlap",
    "font": "the font all at once (a shorthand: size, family and more)",
    "font-size": "the size of the text",
    "font-weight": "how bold the text is",
    "line-height": "the height of each line of text",
    "transform": "a transformation (move, turn, scale) applied when it is drawn",
    "white-space": "how spaces and line breaks in the text are handled",
    "outline": "an outline: a line drawn around the box that takes up no room",
    "outline-offset": "how far outside the border the outline is drawn",
}

COLORS = {"red", "green", "blue", "black", "white", "purple", "orange", "gray", "grey", "yellow"}

_VALUE_NOTES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"^-?\d+(\.\d+)?px$"), "{v}: pixels"),
    (re.compile(r"^-?\d+(\.\d+)?em$"), "{v}: times the font size (em)"),
    (re.compile(r"^-?\d+(\.\d+)?rem$"), "{v}: times the root element's font size (rem, 'root em')"),
    (re.compile(r"^-?\d+(\.\d+)?%$"), "{v}: a percentage of something else"),
    (re.compile(r"^-?\d+(\.\d+)?fr$"), "{v}: a share (fraction) of the space left over"),
    (re.compile(r"^-?\d+(\.\d+)?ch$"), "{v}: about that many characters wide"),
    (re.compile(r"^#[0-9a-fA-F]{3,8}$"), "{v}: a colour written in hexadecimal"),
]

_KEYWORDS = {
    "solid": "solid: a plain line",
    "dashed": "dashed: a dashed line",
    "flex": "flex: a flex container - its children are laid out in a row (flex items)",
    "grid": "grid: a grid container - its children are laid out in rows and columns",
    "block": "block: a block box, on a line of its own",
    "inline": "inline: an inline box, flowing with the text",
    "none": "none",
    "absolute": "absolute: taken out of the normal flow and placed by top/left/right/bottom",
    "relative": "relative: stays in the normal flow and can be nudged from there",
    "sticky": "sticky: scrolls with the page until it reaches its offset (top), then stays there",
    "border-box": "border-box: width and height include the padding and border",
    "content-box": "content-box: width and height are the content only",
    "auto": "auto: the browser works it out",
    "center": "center: in the middle",
    "space-between": "space-between: the first child at the start, the last at the end, the rest spread evenly between",
    "auto-fit": "auto-fit: as many columns as fit",
    "system-ui": "system-ui: the computer's own interface font",
    "sans-serif": "sans-serif: any font without serifs, as a fallback",
}

#: Pseudo-classes and pseudo-elements: when a selector matches.
_PSEUDO = {
    "hover": "while the mouse is over it",
    "focus": "while it has focus (it is what the keyboard types into or acts on)",
    "focus-visible": "while it has focus and the browser shows that, as when you Tab to it",
    "root": "the root element, which is <html>",
    "before": "a box the browser generates as its first child (::before)",
    "after": "a box the browser generates as its last child (::after)",
}


def _declarations(block: str) -> list[tuple[str, str]]:
    out = []
    for part in block.split(";"):
        if ":" in part:
            prop, value = part.split(":", 1)
            if prop.strip():
                out.append((prop.strip(), value.strip()))
    return out


def _words(value: str) -> list[str]:
    """Split a value on spaces and commas, keeping a function call whole."""
    out, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and (ch.isspace() or ch == ","):
            if cur:
                out.append(cur)
            cur = ""
            continue
        cur += ch
    if cur:
        out.append(cur)
    return out


def _words_commas(args: str) -> list[str]:
    """Split function arguments on the commas that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for ch in args:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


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
    m = re.match(r"^([-\w]+)\((.*)\)$", v, re.S)
    if not m:
        return ""
    fn, args = m.group(1), m.group(2).strip()
    parts = _words_commas(args) if fn != "rgb" else [args]
    if fn == "translateX":
        return f"{v}: move it sideways by {args}"
    if fn == "var":
        if len(parts) > 1:
            return f"{v}: the value of the custom property {parts[0]}, or {parts[1]} if it has none"
        return f"{v}: the value of the custom property {parts[0]}"
    if fn == "repeat" and len(parts) == 2 and parts[0] == "auto-fit":
        inner = _value(parts[1])
        return f"{v}: as many columns as fit, each " + (inner.split(": ", 1)[1] if inner else parts[1])
    if fn == "repeat" and len(parts) == 2:
        inner = _value(parts[1])
        return f"{v}: {parts[0]} columns, each {parts[1]}" + (f" ({inner})" if inner else "")
    if fn == "minmax" and len(parts) == 2:
        return f"{v}: at least {parts[0]}, at most {parts[1]}"
    if fn == "rgb":
        return f"{v}: a colour from red, green and blue amounts (after / is how see-through it is)"
    return f"{v}: the function {fn}()"


def _declaration(prop: str, value: str, lead: bool = False) -> str:
    """What one declaration does. `lead`: start with "Sets ..." (the row
    already shows the declaration); else name it first, for prose."""
    if prop.startswith("--"):
        return (f"Declares a custom property (a variable) named {prop}, holding {value}. "
                f"Any rule can use it with var({prop}), and it is passed down to every element inside.")
    important = "!important" in value
    value = value.replace("!important", "").strip()
    meaning = PROPERTIES.get(prop.lower())
    what = meaning if meaning else f"the {prop} property"
    head = f"Sets {what}" if lead else f"{prop}: {value} sets {what}"
    words = _words(value)
    notes = [n for n in (_value(w) for w in words) if n]
    if prop in ("padding", "margin") and len(words) == 1:
        notes.insert(0, "one value means all four sides get it")
    if prop in ("padding", "margin") and len(words) == 2:
        notes.insert(0, "two values mean top and bottom get the first, left and right the second")
    if prop == "border" and len(words) == 3:
        notes.insert(0, f"width {words[0]}, style {words[1]}, colour {words[2]}")
    if prop == "box-shadow" and len(words) >= 4:
        notes.insert(0, f"{words[0]} across, {words[1]} down, blurred over {words[2]}")
    if prop == "flex" and value == "1":
        notes = ["flex: 1 means every item with it takes an equal share of the free space"]
    if prop == "line-height" and re.fullmatch(r"\d+(\.\d+)?", value):
        notes = [f"{value}: a plain number, meaning {value} times the element's own font size"]
    if prop == "margin-inline" and value == "auto":
        notes = ["auto on both sides splits the spare room equally, which centres the box"]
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
    m = re.match(r"^(.*?)::([-\w]+)$", compound)
    if m:
        owner = _simple(m.group(1) or "*")
        what = _PSEUDO.get(m.group(2), f"the ::{m.group(2)} pseudo-element")
        return f"{what}, on {owner.replace('every ', 'each ', 1)}"
    if compound == ":root":
        return _PSEUDO["root"]
    tag = re.match(r"^[A-Za-z][A-Za-z0-9]*", compound)
    rest = compound[tag.end():] if tag else compound
    bits, states = [], []
    for cls, ident, attr, pseudo in re.findall(r"\.([-\w]+)|#([-\w]+)|\[([^\]]+)\]|:([-\w]+)", rest):
        if cls:
            bits.append(f"class {cls}")
        elif ident:
            bits.append(f"id {ident}")
        elif attr:
            bits.append(f"the attribute {attr}")
        else:
            states.append(_PSEUDO.get(pseudo, f"in the state :{pseudo}"))
    noun = f"<{tag.group(0)}> element" if tag else "element"
    text = f"every {noun}"
    if bits:
        joined = " and ".join(bits) if len(bits) <= 2 else ", ".join(bits[:-1]) + " and " + bits[-1]
        text += f" with {joined}"
    if states:
        text += ", " + " and ".join(states)
    return text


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


def _at_rule(prelude: str) -> str:
    m = re.match(r"@media\s*\(\s*min-width:\s*([^)]+)\)", prelude)
    if m:
        return (f"A media query: the rules inside apply only when the window is at least {m.group(1).strip()} "
                f"wide. Narrower than that, they are skipped.")
    m = re.match(r"@media\s*\(\s*max-width:\s*([^)]+)\)", prelude)
    if m:
        return f"A media query: the rules inside apply only when the window is at most {m.group(1).strip()} wide."
    if prelude.startswith("@media"):
        return "A media query: the rules inside apply only when the condition is true."
    return f"An at-rule ({prelude.split()[0]}): a special instruction to the browser."


def css_rows(code: str) -> list[dict]:
    """One row per rule (its selector), at-rule and declaration, nested."""
    code = re.sub(r"/\*.*?\*/", " ", code, flags=re.S)
    rows: list[dict] = []
    depth = 0
    buf = ""

    def declaration(text: str) -> None:
        text = text.strip()
        if ":" in text and depth > 0:
            prop, value = text.split(":", 1)
            prop, value = prop.strip(), value.strip()
            if prop:
                rows.append({"source": f"{prop}: {value};", "depth": depth,
                             "text": _declaration(prop, value, lead=True)})

    for ch in code:
        if ch == "{":
            prelude = " ".join(buf.split())
            buf = ""
            if prelude.startswith("@"):
                rows.append({"source": prelude + " { ... }", "depth": depth, "text": _at_rule(prelude)})
            elif prelude:
                rows.append({"source": prelude + " { ... }", "depth": depth,
                             "text": f"A rule. Its selector, {prelude}, picks {_selector(prelude)}."})
            depth += 1
        elif ch == ";":
            declaration(buf)
            buf = ""
        elif ch == "}":
            declaration(buf)
            buf = ""
            depth = max(0, depth - 1)
        else:
            buf += ch
    return rows


def explain_web(html: str, css: str) -> dict:
    """Both halves of a page, for the Styles screen."""
    return {"html": html_rows(html), "css": css_rows(css) if css.strip() else []}


def explain_drill(code: str) -> dict:
    """A Type it drill: markup or a stylesheet, never both.

    Not a quiz, so nothing here is held back: the rows can say what the
    code does as well as what it means."""
    if code.lstrip().startswith("<"):
        return {"kind": "HTML", "rows": html_rows(code)}
    return {"kind": "CSS", "rows": css_rows(code)}
