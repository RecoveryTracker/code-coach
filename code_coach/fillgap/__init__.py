"""Fill the gap: a working program with pieces missing, from one piece to most of it.

Nothing is written for this mode. A round is a Workbook exercise with some of its reference answer taken out, so every
language with a Workbook has it, and a check runs the filled-in program and compares what it prints: any piece that works
is right. Each page fades over three steps (`STEPS`), and after the last one comes the Workbook's empty box.

Which pieces go is one rule for every language: what the page teaches goes first, which is what its exercises share and
other pages rarely use. A piece only goes if it can be worked out from what is left (`_gaps_wanted`).
"""

from __future__ import annotations

import functools
import math
import re
from collections import Counter
from dataclasses import dataclass

from code_coach.gotchas import langs
from code_coach.workbook import Exercise, Page, pages

#: (name, what it asks), easiest first. A page's three checks are these three.
STEPS = (("One gap", "One piece is missing."),
         ("A few gaps", "A few more pieces are missing."),
         ("Mostly gaps", "Most of the program is missing."))
#: Pages that only repeat an earlier idea are left to the Workbook.
TIERS = ("beginner", "intermediate", "advanced")
#: Never more than this many boxes in one program.
MOST = 12
#: A page needs this many exercises long enough for the last two steps, so no two steps show the same program.
ENOUGH = 6

#: Pieces that make no difference to what their page's first program prints, so anything typed there would pass
#: (found by `test_the_one_gap_always_matters`): a guard that program never needs, a name nothing reads.
IDLE = {("sh-array", "dog"), ("sh-array", "sea"), ("sh-array", "horse"), ("sh-array", "owl"), ("typed-dict", "name"),
        ("js-deep-equal", "false"), ("js-lift-split", "day"), ("py-web-wsgi", "environ"),
        ("algo-graph-reach", "continue"), ("algo-grid-flood", "continue")}

_OPERATOR = (r"<=>|===|!==|\*\*=|//=|<<=|>>=|\.\.=|\.\.<|\?\?=|->|=>|:=|==|!=|=~|<=|>=|&&|\|\||\+\+|--|\+=|-=|\*=|/=|%=|"
             r"\|=|&=|\^=|\?\?|\?\.|<<|>>|\*\*|//|\.\.\.|\.\.|::|\|>|[-+*/%<>|&^!?~]")
_NAME = r"[^\W\d]\w*[!?]?"
_LISP_WORD = r"[^\s()'\"`,;]+"
#: `$name`, or a command, an option or a file name, whole.
_BASH_WORD = r"\$\w+|(?:[^\W\d]|[*.~/-](?=[\w.*/]))[\w.*/-]*"
_NUMBER = r"\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?"
#: Lines that only bring something in.
_IMPORT = re.compile(r"\s*(?:#include|import\b|from\b.*\bimport\b|using\b|use\b|require|package\b|<\?php|#\+)")


@dataclass(frozen=True)
class Token:
    text: str
    start: int
    kind: str  # name, number, string or operator


@dataclass(frozen=True)
class Gap:
    start: int
    text: str


def syntax_of(language: str) -> langs.Syntax:
    """The colouring rules the Gotchas keep, which also say where a language's strings and comments are."""
    known = {lang.id: lang.syntax for lang in langs.LANGS}
    return known.get("sql" if language == "postgresql" else language) or langs.Syntax()


@functools.cache
def _keywords(language: str) -> frozenset[str]:
    syntax = syntax_of(language)
    return frozenset(syntax.keywords + syntax.types + syntax.consts)


@functools.cache
def _pattern(language: str) -> re.Pattern[str]:
    syntax = syntax_of(language)
    parts = [re.escape(mark) + r"[^\n]*" for mark in syntax.line_comments if mark]
    parts += [re.escape(a) + r"[\s\S]*?" + re.escape(b) for a, b in syntax.block_comments]
    if language == "bash":  # `#` is a comment only at the start of a word, and what is in quotes is still code
        parts, string = [r"(?<!\S)#[^\n]*"], r"(?!)"
    else:
        string = r"[rbfRBF]{0,2}\"\"\"[\s\S]*?\"\"\"|" if syntax.triple else ""
        prefix = r"(?:\b[rbfRBF]{1,2})?" if syntax.prefixes else r"\$?" if language == "csharp" else ""
        string += "|".join(rf"{prefix}{q}(?:\\.|[^\\{q}])*{q}" for q in syntax.quotes if q != "'")
        if "'" in syntax.quotes:
            string += r"|'(?:\\[^'\n]+|[^\\'\n])'" if syntax.char_literals else rf"|{prefix}'(?:\\.|[^\\'\n])*'"
    word = _LISP_WORD if syntax.lisp else _BASH_WORD if language == "bash" else _NAME
    number = _NUMBER + (r"(?=[\s()])" if syntax.lisp else "")
    skip = "|".join(parts) or r"(?!)"
    return re.compile(rf"(?P<skip>{skip})|(?P<string>{string})|(?P<number>{number})|(?P<name>{word})|"
                      rf"(?P<operator>{_OPERATOR})", re.MULTILINE)


def tokens(code: str, language: str) -> list[Token]:
    """The pieces of a program that could be taken out: never a bracket, a comma or a comment."""
    return list(_tokens(code, language))


@functools.lru_cache(maxsize=40000)
def _tokens(code: str, language: str) -> tuple[Token, ...]:
    return tuple(Token(m.group(), m.start(), m.lastgroup or "") for m in _pattern(language).finditer(code)
                 if m.lastgroup != "skip")


@functools.cache
def rounds(language: str) -> tuple[Page, ...]:
    """The pages this mode has in a language, in the book's order."""
    return tuple(p for p in pages(language) if p.tier in TIERS and _fades(p, language))


@functools.cache
def _spread(language: str) -> tuple[Counter[str], Counter[str], int]:
    """How many pages use each piece, and each whole line, and how many pages there are."""
    pieces, lines, count = Counter(), Counter(), 0
    for p in pages(language):
        if p.tier in TIERS:
            code = p.exercises[0].answer(language) or ""
            pieces.update({t.text for t in tokens(code, language)})
            lines.update({line.strip() for line in code.splitlines()})
            count += 1
    return pieces, lines, count


_shares: dict[tuple[str, str], dict[str, float]] = {}


def _shared(page: Page, language: str) -> dict[str, float]:
    """How much of the page's exercises each piece turns up in, from 0 to 1."""
    if (page.id, language) not in _shares:
        _shares[page.id, language] = _count_shares(page, language)
    return _shares[page.id, language]


def _count_shares(page: Page, language: str) -> dict[str, float]:
    seen = Counter(t for e in page.exercises for t in {x.text for x in tokens(e.answer(language) or "", language)})
    return {text: n / len(page.exercises) for text, n in seen.items()}


def _frame(code: str, language: str) -> list[tuple[int, int]]:
    """The spans of lines that are there in most programs of the language, whatever they do."""
    _, lines, count = _spread(language)
    spans, at = [], 0
    for line in code.splitlines(keepends=True):
        if _IMPORT.match(line) or (count >= 8 and lines[line.strip()] > count * 0.2):
            spans.append((at, at + len(line)))
        at += len(line)
    return spans


def _literal(text: str) -> str:
    return re.sub(r"^\$?[A-Za-z]{0,2}(['\"`]+)([\s\S]*)\1$", r"\2", text)


_wanted: dict[tuple[str, str], tuple[Gap, ...]] = {}


def _gaps_wanted(page: Page, e: Exercise, language: str) -> tuple[Gap, ...]:
    if (e.id, language) not in _wanted:
        _wanted[e.id, language] = _choose(page, e.prompt, e.answer(language) or "", language)
    return _wanted[e.id, language]


def _is_command(code: str, t: Token) -> bool:
    """A Bash word where a command goes, and not a variable or a function being named."""
    return bool(re.search(r"(?:^|[|;(&]|\bdo|\bthen|\belse)[ \t]*$", code[:t.start], re.MULTILINE)
                and not re.match(r"=|\+=|\(\)", code[t.start + len(t.text):]))


def _is_naming(code: str, t: Token) -> bool:
    """A variable being given its name (`x = `, `a, b = `, `for x in`): when it is used nowhere else, any name would do."""
    return bool(re.match(r"(?:\s*,\s*\w+)*\s+:?=(?![=~])", code[t.start + len(t.text):])
                or re.search(r"\b(?:for|let|var|val|const|mut)\s+[\w\s,(]*$", code[:t.start]))


def _is_ignored(code: str, t: Token, language: str) -> bool:
    """Python's `...` on its own and its type notes: they are for the reader, so any would run the same."""
    if language != "python":
        return False
    line = code[code.rfind("\n", 0, t.start) + 1:t.start]
    return t.text == "..." or bool(
        re.search(r"->[^:]*$", line) or re.match(r"\s*(?!else|try|finally)\w+\s*:[^=]*$", line)
        or re.match(r"\s*(?:async\s+)?def\b.*\w\s*:[^=,]*$", line))


def _choose(page: Page, prompt: str, code: str, language: str) -> tuple[Gap, ...]:
    """Every piece that may go, the most telling first.

    A name used more than once keeps its first mention, so nobody has to guess what a variable was called. A number or a
    piece of text goes only when the sentence says it, or every exercise on the page has it.
    """
    pieces, _, count = _spread(language)
    shared, frame, seen, found = _shared(page, language), _frame(code, language), set(), []
    everything = tokens(code, language)
    times, taken = Counter(t.text.lstrip("$") for t in everything), Counter()
    for t in everything:
        name = t.text.lstrip("$")  # Bash makes `big` and uses it as `$big`: the same name
        first = name not in seen
        seen.add(name)
        if any(a <= t.start < b for a, b in frame):
            continue
        if (page.id, t.text) in IDLE or _is_ignored(code, t, language):
            continue
        share = shared.get(t.text, 0)
        if t.kind in ("number", "string"):
            inside = _literal(t.text)
            said = re.search(rf"(?<!\w){re.escape(inside)}(?!\w)", prompt) if inside.strip() else None
            if not said and share < 1:
                continue
            score = 0.05
        else:
            if t.kind == "name" and times[name] > 1 and first:
                continue
            if t.text == "_" or (t.kind == "name" and times[name] == 1 and t.text not in _keywords(language)
                                 and _is_naming(code, t)):
                continue
            if t.kind == "name" and share < 0.5 and pieces[t.text] < 2 and t.text not in prompt \
                    and not (language == "bash" and _is_command(code, t)):
                continue
            score = share * math.log((count + 1) / (pieces[t.text] + 0.5)) + (0.1 if t.kind == "name" else 0)
            if t.kind == "name" and times[name] > 1 and t.text not in _keywords(language):
                score *= 0.3  # most likely one of the program's own names: telling, but not what is being taught
        score *= 0.4 ** taken[t.text]  # the same piece again is worth much less than a different one
        taken[t.text] += 1
        found.append((-score, t.start, Gap(t.start, t.text)))
    return tuple(g for _, _, g in sorted(found, key=lambda x: x[:2]))


def _sizes(n: int) -> tuple[int, int, int]:
    """How many gaps each step has when `n` pieces may go."""
    few = min(5, max(2, round(n * 0.35)))
    return 1, few, min(MOST, max(few + 1, round(n * 0.8)))


def _room(page: Page, e: Exercise, language: str) -> int:
    """How many pieces may go from an exercise."""
    return len(_gaps_wanted(page, e, language))


def _fades(page: Page, language: str) -> bool:
    found = 0
    for e in page.exercises:
        found += _room(page, e, language) >= 3
        if found == ENOUGH:
            return True
    return False


def pool(page: Page, step: int, language: str) -> tuple[Exercise, ...]:
    """The exercises a step deals, in order: only ones long enough for it, each step starting a third further on."""
    fit = [e for e in page.exercises if _room(page, e, language) >= (3 if step else 1)]
    start = step * len(fit) // 3
    return tuple(fit[start:] + fit[:start])


def exercise_for(page: Page, step: int, turn: int, language: str) -> Exercise:
    dealt = pool(page, step, language)
    return dealt[turn % len(dealt)]


def gaps(page: Page, e: Exercise, step: int, language: str) -> tuple[Gap, ...]:
    """The gaps of one round, in the order they come in the program."""
    wanted = _gaps_wanted(page, e, language)
    return tuple(sorted(wanted[:_sizes(len(wanted))[step]], key=lambda g: g.start))


def pieces(code: str, holes: tuple[Gap, ...]) -> list[str]:
    """The code around the gaps: one more piece than there are gaps."""
    out, at = [], 0
    for g in holes:
        out.append(code[at:g.start])
        at = g.start + len(g.text)
    return [*out, code[at:]]


def fill(around: list[str], typed: list[str]) -> str:
    """The program with what was typed in its gaps."""
    return "".join(a + b for a, b in zip(around, [*typed, ""], strict=True))
