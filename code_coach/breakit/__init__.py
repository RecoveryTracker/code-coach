"""Break it: a function, what it promises, and you - find an input that makes it break the promise.

Bug Hunt starts from a report that something is wrong. Here nobody has noticed anything: you are given working-looking
code and asked to think of the input its author did not. That is what writing a good test is.

A `Round` has one or more `Crack`s: different ways to break it. An input is run for real (`run.py`), its answer is
compared with the round's Python oracle, and the cracks it opens are the ones whose `when` is true of it. Each crack
remembers your smallest breaking input, in characters as you would type it (`size`), next to the smallest there is
(`Crack.smallest`, held to an exhaustive search by tests/test_breakit.py).

Rounds are found by file name: every `content_*.py` here with a `ROUNDS` tuple.
"""

from __future__ import annotations

import copy
import functools
import importlib
import json
import pkgutil
from dataclasses import dataclass
from typing import Any, Callable

from code_coach.bughunt import BadInput, parse_args

#: The Breaker's kit: the ideas that break things, collected as you use them. id -> (name, what to try).
KIT: dict[str, tuple[str, str]] = {
    "nothing": ("Nothing at all", "Send an empty list or empty text."),
    "one": ("Just one", "Send a single item, where the code expects a few."),
    "zero": ("Zero", "Send 0, which some code mistakes for nothing."),
    "negative": ("Below zero", "Send a negative number."),
    "repeat": ("The same thing twice", "Send repeats, side by side."),
    "edge": ("Right on the edge", "Send the exact number a rule changes at."),
    "uneven": ("Doesn't divide evenly", "Send a count that leaves something over, or an even one with no middle."),
    "order": ("Out of order", "Send values that are not sorted, or that sort differently as text."),
    "text": ("Awkward text", "Send spaces, capitals and punctuation in odd places."),
    "yours": ("What you handed over", "Check whether your own list was changed by the call."),
    "names": ("Unlucky words", "Send a word the language already uses for something."),
    "forever": ("Going forever", "Send something the loop can never finish."),
}

LANGUAGES = ("python", "javascript")


@dataclass(frozen=True)
class Crack:
    """One way to break a round."""

    id: str
    #: The KIT idea it teaches.
    kit: str
    title: str
    #: Why it breaks and what would fix it; shown once found.
    why: str
    hint: str
    #: Whether a breaking input (its arguments) breaks it in this way.
    when: Callable[..., bool]
    #: An input that opens it, as small as one can be.
    smallest: tuple
    #: It breaks by never finishing.
    hangs: bool = False


@dataclass(frozen=True)
class Round:
    id: str
    title: str
    language: str
    level: int
    name: str
    params: tuple[str, ...]
    #: One per parameter: "int", "int?" (or null), "text", "ints", "texts".
    types: tuple[str, ...]
    #: What the function says it does, in full: a break is only fair if the promise covers it.
    promise: str
    #: What you are allowed to send, in words; `allows` is the same rule as code ("" or why not).
    send: str
    code: str
    solve: Callable[..., Any]
    cracks: tuple[Crack, ...]
    allows: Callable[..., str] | None = None
    #: The promise includes leaving the caller's list alone.
    keeps: bool = False
    #: The code stays hidden until you have broken it once.
    sealed: bool = False

    def crack(self, crack_id: str) -> Crack:
        return next(c for c in self.cracks if c.id == crack_id)


# ── Inputs ──────────────────────────────────────────────────────────────

_WORDS = {"int": "a whole number", "int?": "a whole number or null", "text": "text in quotes",
          "ints": "a list of whole numbers, like [1, 2]", "texts": 'a list of texts, like ["a", "b"]'}
MAX_NUMBER = 10**9


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _fits(kind: str, v: Any) -> bool:
    if kind == "int":
        return _is_int(v)
    if kind == "int?":
        return v is None or _is_int(v)
    if kind == "text":
        return isinstance(v, str)
    return isinstance(v, list) and all(_is_int(x) if kind == "ints" else isinstance(x, str) for x in v)


def refusal(r: Round, args: tuple) -> str:
    """Why the promise does not cover this input, or "" when it does."""
    for name, kind, v in zip(r.params, r.types, args):
        if not _fits(kind, v):
            return f"{name} has to be {_WORDS[kind]}."
        for x in v if isinstance(v, list) else [v]:
            if _is_int(x) and abs(x) > MAX_NUMBER:
                return "Keep the numbers under a billion - there is a smaller way in."
            if isinstance(x, str) and not all(" " <= ch <= "~" for ch in x):
                return "Keep to the plain characters on a keyboard."
    return r.allows(*args) if r.allows else ""


def read_input(r: Round, text: str) -> tuple:
    """The typed arguments as values; BadInput says why not."""
    args = parse_args(text, len(r.params), r.name)
    why = refusal(r, args)
    if why:
        raise BadInput(f"That's outside the promise: {why[0].lower()}{why[1:]}")
    return args


def size(args: tuple) -> int:
    """How long an input is: its characters with no optional spaces, so [1, 2] and [1,2] are both 5."""
    return len(json.dumps(list(args), separators=(",", ":"))) - 2


def show(value: Any, language: str) -> str:
    """A value the way the language writes it."""
    return repr(value) if language == "python" else json.dumps(value)


def show_call(r: Round, args: tuple) -> str:
    return f"{r.name}({', '.join(show(a, r.language) for a in args)})"


def oracle(r: Round, args: tuple) -> Any:
    return r.solve(*copy.deepcopy(args))


def cracks_opened(r: Round, args: tuple) -> list[Crack]:
    """The cracks a breaking input opens (ask only about an input that did break it)."""
    return [c for c in r.cracks if c.when(*copy.deepcopy(args))]


# ── The rounds ──────────────────────────────────────────────────────────

#: Content files that did not import: name -> the error. A test holds it empty.
LOAD_ERRORS: dict[str, str] = {}


@functools.cache
def rounds() -> tuple[Round, ...]:
    """Every round, easiest first within a language."""
    found: list[Round] = []
    for m in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        if not m.name.startswith("content_"):
            continue
        try:
            found += importlib.import_module(f"{__name__}.{m.name}").ROUNDS
        except Exception as e:  # noqa: BLE001 - one bad file must not take the app down
            LOAD_ERRORS[m.name] = f"{type(e).__name__}: {e}"
    return tuple(sorted(found, key=lambda r: (LANGUAGES.index(r.language), r.level)))


def get(round_id: str) -> Round | None:
    return next((r for r in rounds() if r.id == round_id), None)


def language_for(app_language: str | None) -> str:
    """The rounds shown for the app's language: TypeScript plays JavaScript's; "" when there are none."""
    language = {"typescript": "javascript"}.get(app_language or "python", app_language or "python")
    return language if language in LANGUAGES else ""
