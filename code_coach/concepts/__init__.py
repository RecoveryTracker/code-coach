"""Concept questions: the half of an interview that is not a coding problem.

Systems and quant interviews spend as long on "what actually happens when you
take a page fault" as they do on any algorithm, and no amount of LeetCode
prepares you for that. This is that material: short questions with answers
you could say out loud, grouped by the thing they are really about.

The answers are written to be *said*, not recited. Where there is a number
worth memorising it is given, and where the honest answer is "it depends", it
says what it depends on rather than hedging.

Most of it is language-agnostic — a page fault is a page fault — so those
topics are offered to everyone. The exception is the one topic per language
about that language's own semantics, which is shown only to whoever is
writing it. Otherwise the first thing a Python student saw was the rule of
five, which is true and not theirs.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Question:
    """One thing worth being able to answer without thinking about it."""

    ask: str
    answer: str
    # The follow-up an interviewer reaches for when you answer the first one
    # well. Optional, because not every question has an obvious one.
    follow_up: str = ""


@dataclass(frozen=True)
class Topic:
    id: str
    name: str
    blurb: str
    order: int
    questions: tuple[Question, ...] = field(default_factory=tuple)
    # Which languages this topic belongs to. Empty means all of them, which
    # is the common case: most of this material is about the machine rather
    # than about any language written on it.
    languages: tuple[str, ...] = field(default_factory=tuple)
    # The heading the topic is filed under on the screen. Blank: worked out from where it sits (see `group_of`).
    group: str = ""

    def belongs_to(self, language: str | None) -> bool:
        if not self.languages:
            return True
        return language in self.languages


def _q(ask: str, answer: str, follow_up: str = "") -> Question:
    return Question(ask=ask, answer=answer, follow_up=follow_up)


def topics(language: str | None = None) -> tuple[Topic, ...]:
    """Every topic, from all four banks, in the order they are read.

    The split across files is only so none of them has to be scrolled past to
    reach the next; from the outside it is one bank.

    Pass a language to get the topics that student should see: the shared
    ones plus that language's own. Pass nothing to get all of them, which is
    what the tests and the counts want.
    """
    from code_coach.concepts.bank import TOPICS
    from code_coach.concepts.bank2 import MORE_TOPICS
    from code_coach.concepts.bank3 import LANGUAGE_TOPICS
    from code_coach.concepts.bank4 import INTERVIEW_TOPICS
    from code_coach.concepts.bank5 import PYTHON_INTERVIEW_TOPICS

    everything = (TOPICS + MORE_TOPICS + LANGUAGE_TOPICS + INTERVIEW_TOPICS + PYTHON_INTERVIEW_TOPICS
                  + _discovered())
    if language is None:
        chosen = everything
    else:
        chosen = tuple(t for t in everything if t.belongs_to(language))
    return tuple(sorted(chosen, key=lambda t: (t.order, t.name)))


#: A `bank_*.py` that failed to import (or has no TOPICS): skipped and named here, never fatal; a test holds it empty.
LOAD_ERRORS: dict[str, str] = {}

_FOUND: tuple[Topic, ...] | None = None


def _discovered() -> tuple[Topic, ...]:
    """Every `bank_<name>.py` beside this file with a `TOPICS` tuple, FOUND BY NAME: a new set of topics is a new
    file, nothing to register. (The five older banks, `bank.py` ... `bank5.py`, are imported by name above.)"""
    global _FOUND
    if _FOUND is None:
        import importlib
        import pkgutil

        found: list[Topic] = []
        for info in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
            if not info.name.startswith("bank_"):
                continue
            try:
                found += list(importlib.import_module(f"{__name__}.{info.name}").TOPICS)
            except Exception as exc:  # noqa: BLE001 - a broken bank must not take the screen down
                LOAD_ERRORS[info.name] = f"{type(exc).__name__}: {exc}"
        _FOUND = tuple(found)
    return _FOUND


#: The headings of the topic list, in the order they are shown.
GROUPS = ("Your language", "Interview basics", "Git & the command line", "Networks & APIs", "Memory", "Web",
          "Security", "Systems", "Machine learning", "Versions & history", "Culture")


def group_of(t: Topic) -> str:
    """The heading a topic sits under: its own `group`, else a language topic is "Your language", the web topics
    (orders 190-250) are "Web" and the rest of the older bank is "Systems"."""
    if t.group:
        return t.group
    if t.languages:
        return "Your language"
    if 190 <= t.order <= 250:
        return "Web"
    return "Systems"


def question_key(topic_id: str, ask: str) -> str:
    """How a question is named in the saved progress and in Momentum ("concept" awards): the topic id and a short
    hash of the question's words, so inserting or reordering questions never moves a mark onto another one."""
    import hashlib

    return f"{topic_id}:{hashlib.sha1(ask.strip().encode('utf-8')).hexdigest()[:8]}"


@functools.cache
def all_keys() -> frozenset[str]:
    return frozenset({question_key(t.id, q.ask) for t in topics() for q in t.questions})


def topic(topic_id: str) -> Topic | None:
    return next((t for t in topics() if t.id == topic_id), None)


def question_count(language: str | None = None) -> int:
    return sum(len(t.questions) for t in topics(language))


def languages_with_topics() -> tuple[str, ...]:
    """Which languages have a semantics topic of their own."""
    return tuple(sorted({lang for t in topics() for lang in t.languages}))


def payload(language: str | None = None) -> list[dict]:
    """Everything this student should see, for the Concepts screen."""
    return [
        {
            "id": t.id,
            "name": t.name,
            "blurb": t.blurb,
            "order": t.order,
            "group": group_of(t),
            "questions": [
                {
                    "key": question_key(t.id, q.ask),
                    "ask": q.ask,
                    "answer": q.answer,
                    "follow_up": q.follow_up,
                }
                for q in t.questions
            ],
        }
        for t in topics(language)
    ]
