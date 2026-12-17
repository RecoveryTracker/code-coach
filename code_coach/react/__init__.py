"""Read React code and say what it does.

The Flutter tab's twin for React (filed under JavaScript, the way Flutter
sits under Dart). A question is one small React file - imports, a default
export - and one thing to work out about it: the HTML it puts in the page,
what is logged and in what order, what the screen shows after a click,
which components render again.

Where the answers come from
---------------------------
React. `tests/react_oracle.py` bundles every snippet with esbuild and the
React 19 in `web/node_modules`, mounts each default export with
`react-dom/client` in headless Chrome, runs the question's `probe` (clicks,
reads the page, reads what was logged) and the suite requires the result to
be exactly `answer`. The answer itself is written by hand.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReactQuestion:
    """One piece of React code and one question about it."""

    id: str
    name: str
    family: str
    #: 1 to 5, easiest first within a family.
    level: int
    #: A whole module: its imports and a default-exported component, which
    #: is what gets mounted. Kept to 30 lines.
    code: str
    question: str
    answer: str
    #: What people say instead. Sorted in with the answer.
    decoys: tuple[str, ...]
    why: str
    #: The body of an async JavaScript function run after mounting the
    #: default export, returning a string held equal to `answer`. In scope:
    #: `html()` (the container's innerHTML), `text()` (its textContent),
    #: `click(label)` (a button by its text, inside act), `logs` (every
    #: console.log, each call's arguments joined by a space), `said()`
    #: (`logs` joined by ", "). Empty means `return html();`.
    probe: str = ""
    language: str = "javascript"

    @property
    def choices(self) -> tuple[str, ...]:
        """Everything on offer, in an order that says nothing."""
        return tuple(sorted({self.answer, *self.decoys}))


def _everything() -> tuple[ReactQuestion, ...]:
    from code_coach.react.content import QUESTIONS

    return QUESTIONS


def questions(family: str | None = None) -> tuple[ReactQuestion, ...]:
    """Every one, or one family's, easiest first within the family."""
    everything = _everything()
    if family is not None:
        everything = tuple(q for q in everything if q.family == family)
    return tuple(sorted(everything, key=lambda q: q.level))


def families() -> tuple[str, ...]:
    seen: list[str] = []
    for q in _everything():
        if q.family not in seen:
            seen.append(q.family)
    return tuple(seen)


def question(question_id: str) -> ReactQuestion | None:
    return next((q for q in questions() if q.id == question_id), None)
