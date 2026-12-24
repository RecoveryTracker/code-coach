"""Your game: pick a starter, then mod it. The one program keeps growing, and it is yours.

A `Starter` is a short, whole JavaScript game (content_*.py, found by file name). A `Mod` is a card: a goal in words
and a check that plays your program to see if it is true yet. You write the change yourself, anywhere you like.

Mods are taken in any order, so a check may only rely on what its card says and on the starter's own names (`names`).
`edits` is one way to do it, shown on request; tests/test_yourgame.py adds them in many orders and plays every check
before (it must fail) and after (it must pass).

The code runs in the Canvas harness (code_coach/canvas): live in the browser, and in node for a check.
"""

from __future__ import annotations

import functools
import importlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from code_coach.canvas import CheckResult, run_check

HERE = Path(__file__).resolve().parent
LOAD_ERRORS: dict[str, str] = {}

#: What your game is called as it grows: (mods needed, name).
STAGES = ((0, "Prototype"), (2, "Playable"), (5, "Packed"), (8, "Polished"), (10, "Masterpiece"))


@dataclass(frozen=True)
class Edit:
    """One change to the code. `line` is a whole line of it, without its indent."""

    how: str  # after | before | instead
    line: str
    code: str


@dataclass(frozen=True)
class Mod:
    id: str
    title: str
    level: int  # 1 to 3
    teaches: str
    goal: str
    hint: str
    check: str
    edits: tuple[Edit, ...]
    needs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Starter:
    id: str
    name: str
    blurb: str
    controls: str
    code: str
    #: The starter's own names that checks use; the screen says to keep them.
    names: tuple[str, ...]
    #: JavaScript helpers put in front of every check of this starter.
    helpers: str
    #: Plays the game for a while: does it still run?
    health: str
    mods: tuple[Mod, ...]
    order: int = 100


def after(line: str, code: str) -> Edit:
    return Edit("after", line, code.strip("\n"))


def before(line: str, code: str) -> Edit:
    return Edit("before", line, code.strip("\n"))


def instead(line: str, code: str) -> Edit:
    return Edit("instead", line, code.strip("\n"))


def apply(code: str, edits: tuple[Edit, ...]) -> str:
    """The code with the edits made. ValueError when a line is missing or not the only one like it."""
    lines = code.split("\n")
    for e in edits:
        at = [i for i, text in enumerate(lines) if text.strip() == e.line]
        if len(at) != 1:
            raise ValueError(f"{len(at)} lines are {e.line!r}")
        i, new = at[0], e.code.split("\n")
        lines[i:i + 1] = {"after": [lines[i], *new], "before": [*new, lines[i]], "instead": new}[e.how]
    return "\n".join(lines)


@functools.cache
def starters() -> tuple[Starter, ...]:
    found = []
    for path in sorted(HERE.glob("content_*.py")):
        try:
            found.append(importlib.import_module(f"{__name__}.{path.stem}").STARTER)
        except Exception as e:  # noqa: BLE001 - one bad file must not take the others down
            LOAD_ERRORS[path.stem] = f"{type(e).__name__}: {e}"
    return tuple(sorted(found, key=lambda s: s.order))


def starter(starter_id: str) -> Starter | None:
    return next((s for s in starters() if s.id == starter_id), None)


def mod(s: Starter, mod_id: str) -> Mod | None:
    return next((m for m in s.mods if m.id == mod_id), None)


def stage(mods_done: int) -> tuple[str, int]:
    """(the stage's name, how many more mods until the next one; 0 at the last)."""
    name = [n for need, n in STAGES if mods_done >= need][-1]
    return name, next((need - mods_done for need, _ in STAGES if need > mods_done), 0)


#: In front of every check. `get` reads one of the program's top-level names, or says to keep it.
PRELUDE = """
const has = (name) => { try { return (0, eval)('typeof ' + name) !== 'undefined'; } catch (e) { return false; } };
const get = (name, why) => {
  expect(has(name), why || 'The check looks for `' + name + '`, and your game has no top-level `' + name + '`.');
  return (0, eval)(name);
};
"""


def play(s: Starter, code: str, check: str) -> CheckResult:
    return run_check(code, "\n".join([PRELUDE, s.helpers, check]))


def healthy(s: Starter, code: str) -> CheckResult:
    """Does the game still run for a while, drawing and without an error?"""
    return play(s, code, s.health)


def check_mod(s: Starter, m: Mod, code: str) -> CheckResult:
    """Is the card's goal true of this program, and does the game still run?"""
    with ThreadPoolExecutor(2) as pool:
        well, goal = pool.map(lambda check: play(s, code, check), (s.health, m.check))
    return goal if well.passed else well
