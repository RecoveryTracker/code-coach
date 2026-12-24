"""One round of Fill the gap, and the steps you have passed: `fillgap.json` beside the progress file.

    {"<language>": {"<page id>": {"<step>": "<day>"}}}
A round where a piece was shown can still be finished, but it does not pass its step.
"""

from __future__ import annotations

import datetime
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from code_coach.fillgap import STEPS, Gap, exercise_for, fill, gaps, pieces, pool, rounds, syntax_of
from code_coach.workbook import Exercise, Page, judge

#: Longer than any piece, and short enough that nobody pastes a program into a box.
LONGEST = 200


def _path() -> Path:
    from code_coach.progress.store import active_store

    return active_store().path.with_name("fillgap.json")


def load() -> dict[str, Any]:
    from code_coach.momentum.engine import read_state

    return read_state(_path(), lambda d: d if isinstance(d, dict) else None, dict, "fillgap")


def _passed(data: dict[str, Any], language: str, page_id: str) -> list[bool]:
    pages = data.get(language)
    steps = pages.get(page_id) if isinstance(pages, dict) else None
    return [isinstance(steps, dict) and str(i) in steps for i in range(len(STEPS))]


def _pass(language: str, page_id: str, step: int) -> tuple[list[bool], bool]:
    """Record a step. Returns the page's three steps, and whether this one is new."""
    data = load()
    if _passed(data, language, page_id)[step]:
        return _passed(data, language, page_id), False
    holder = data
    for key in (language, page_id):
        if not isinstance(holder.get(key), dict):
            holder[key] = {}
        holder = holder[key]
    holder[str(step)] = datetime.date.today().isoformat()
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(tmp, path)
    return _passed(data, language, page_id), True


def overview(language: str) -> dict[str, Any]:
    from code_coach.bashbox import files
    from code_coach.languages import get_language

    data = load()
    return {"language": language, "language_name": get_language(language).name,
            "syntax": syntax_of(language).payload(),
            "steps": [{"name": name, "asks": asks} for name, asks in STEPS],
            "files": [{"path": p, "text": t} for p, t in files().items()] if language == "bash" else [],
            "pages": [{"id": p.id, "number": p.number, "name": p.name, "tier": p.tier,
                       "passed": _passed(data, language, p.id)} for p in rounds(language)]}


@dataclass(frozen=True)
class Round:
    language: str
    page: Page
    step: int
    turn: int
    exercise: Exercise
    gaps: tuple[Gap, ...]

    @property
    def _around(self) -> list[str]:
        return pieces(self.exercise.answer(self.language) or "", self.gaps)

    def payload(self) -> dict[str, Any]:
        """The round for the screen: what is missing is never in it."""
        return {"page": self.page.id, "step": self.step, "turn": self.turn, "teaches": self.page.teaches,
                "prompt": self.exercise.prompt, "expect": self.exercise.expect, "around": self._around,
                "programs": len(pool(self.page, self.step, self.language))}

    def _read(self, typed: list[str]) -> list[str]:
        if len(typed) != len(self.gaps):
            raise ValueError(f"This program has {len(self.gaps)} gaps")
        if any("\n" in t or "\r" in t or len(t) > LONGEST for t in typed):
            raise ValueError("Each gap is one short piece, on one line")
        return typed

    def piece(self, gap: int, typed: list[str], show: bool) -> dict[str, Any]:
        """One gap: the piece itself, or its first character and length. `right` when what is there already is it."""
        if not 0 <= gap < len(self.gaps):
            raise LookupError("No such gap")
        text = self.gaps[gap].text
        if show:
            return {"right": False, "text": text, "hint": ""}
        if self._read(typed)[gap].strip() == text:
            return {"right": True, "text": "", "hint": "That one works as it is."}
        said = (f"It starts with {text[0]} and is {len(text)} characters long." if len(text) > 1
                else "It is a single character.")
        return {"right": False, "text": "", "hint": said}

    def check(self, typed: list[str], helped: bool) -> dict[str, Any]:
        if any(not t.strip() for t in self._read(typed)):
            raise ValueError("Fill every gap first")
        verdict = judge(fill(self._around, typed), self.language, self.exercise.expect)
        passed, new = _passed(load(), self.language, self.page.id), False
        if verdict["passed"] and not helped:
            passed, new = _pass(self.language, self.page.id, self.step)
        return {**verdict, "steps": passed, "new": new}


def find(language: str, page_id: str, step: int, turn: int) -> Round:
    page = next((p for p in rounds(language) if p.id == page_id), None)
    if page is None:
        raise LookupError(f"Fill the gap has no page {page_id} in this language")
    if not 0 <= step < len(STEPS) or turn < 0:
        raise LookupError("No such step")
    e = exercise_for(page, step, turn, language)
    return Round(language, page, step, turn, e, gaps(page, e, step, language))
