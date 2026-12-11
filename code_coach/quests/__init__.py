"""Quests: goal-shaped paths through the app's existing material, shown as a quest log.

A quest is a goal ("Bug bounty hunter (web)") cut into chapters (Beginner, Building up, ...); a chapter is a list of
objectives, and an objective is ONE existing thing somewhere in the app: a Workbook page, a Brain Drills activity in a
language, a Magnets puzzle, an HTML & CSS question, a Web Lab challenge, a Bug Hunt... Nothing new is written here;
a quest is a hand-picked route through what is already there, so a beginner sees the first 25 pages and the first few
drills instead of everything at once.

Quests are FOUND BY FILE NAME: every `code_coach/quests/quest_*.py` with a `QUEST` (and an `ORDER`, lower first). A
module that fails to import is skipped and named in `LOAD_ERRORS` (a test holds it empty).

Progress is READ from what each mode already records - nothing is stored for quests themselves:
- workbook   a page is done when every exercise on it is solved (progress.workbook_for(language))
- brain      an activity is done when a round of it has been played in that language (brain_drills.json)
- weblab     a challenge is done when its flag was found (weblab.json)
- concepts   a topic is done when every question in it was revealed (concepts.json)
- any Session source key (forms, predict, magnets, styles, drills, errors, trace, bughunt, regex, puzzles, cases,
  flutter, tickets): done when its count is at least one.
"""

from __future__ import annotations

import functools
import importlib
import pkgutil
from dataclasses import dataclass, field
from typing import Any

#: Where each kind of objective is played (the browser opens this tab).
MODES = {
    "workbook": "workbook", "brain": "brain", "weblab": "weblab",
    "forms": "katas", "predict": "predict", "styles": "styles", "drills": "styles", "magnets": "magnets",
    "errors": "errors", "trace": "trace", "bughunt": "bughunt", "regex": "regex", "puzzles": "puzzles",
    "cases": "cases", "flutter": "flutter", "tickets": "tickets", "concepts": "concepts",
}

#: How an objective's kind is named on screen.
KIND_NAMES = {
    "workbook": "Workbook", "brain": "Brain Drills", "weblab": "Web Lab", "forms": "Forms", "predict": "Predict",
    "styles": "HTML & CSS", "drills": "Type it", "magnets": "Magnets", "errors": "Errors", "trace": "Trace",
    "bughunt": "Bug Hunt", "regex": "Regex", "puzzles": "Puzzles", "cases": "Case files", "flutter": "Flutter",
    "tickets": "Tickets", "concepts": "Concepts",
}

#: The kinds that are written in one language (the objective names it; the app switches to it on Go).
LANGUAGE_KINDS = {"workbook", "brain", "concepts"}


@dataclass(frozen=True)
class Objective:
    kind: str
    id: str
    language: str = ""


@dataclass(frozen=True)
class Chapter:
    name: str
    blurb: str
    objectives: tuple[Objective, ...]


@dataclass(frozen=True)
class Quest:
    id: str
    title: str
    goal: str
    blurb: str
    chapters: tuple[Chapter, ...]
    #: Where to go once the quest is done (shown on the last chapter).
    after: str = ""
    order: int = field(default=100, compare=False)


# ── Writing quests ──────────────────────────────────────────────────────────

def wb(language: str, *pages: str) -> list[Objective]:
    """Workbook pages by id, or a range "1-25" of page NUMBERS in that language's book."""
    out: list[Objective] = []
    for p in pages:
        if "-" in p and p.replace("-", "").isdigit():
            lo, hi = (int(x) for x in p.split("-"))
            ids = _page_ids(language)
            out += [Objective("workbook", ids[n - 1], language) for n in range(lo, hi + 1) if n - 1 < len(ids)]
        else:
            out.append(Objective("workbook", p, language))
    return out


def brain(language: str, *activities: str) -> list[Objective]:
    return [Objective("brain", a, language) for a in activities]


def concepts(language: str, *topics: str) -> list[Objective]:
    """Concepts topics, opened in `language` (the shared topics show in every language; a language's own topic,
    such as c-semantics, only in its own). Done when every question in the topic has been revealed."""
    return [Objective("concepts", t, language) for t in topics]


def of(kind: str, *ids: str) -> list[Objective]:
    return [Objective(kind, i) for i in ids]


def chapter(name: str, blurb: str, *parts: list[Objective]) -> Chapter:
    return Chapter(name, blurb, tuple(o for part in parts for o in part))


def _page_ids(language: str) -> list[str]:
    return list(_workbook_pages(language))


# ── Loading ────────────────────────────────────────────────────────────────

LOAD_ERRORS: dict[str, str] = {}


def _discover() -> tuple[Quest, ...]:
    found: list[Quest] = []
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        if not info.name.startswith("quest_"):
            continue
        try:
            module = importlib.import_module(f"{__name__}.{info.name}")
            q = module.QUEST
            found.append(Quest(**{**q.__dict__, "order": getattr(module, "ORDER", 100)}))
        except Exception as exc:  # noqa: BLE001 - a broken quest must not take the app down
            LOAD_ERRORS[info.name] = f"{type(exc).__name__}: {exc}"
    found.sort(key=lambda q: (q.order, q.title))
    return tuple(found)


_QUESTS: tuple[Quest, ...] | None = None


def quests() -> tuple[Quest, ...]:
    global _QUESTS
    if _QUESTS is None:
        _QUESTS = _discover()
    return _QUESTS


def quest(quest_id: str) -> Quest | None:
    return next((q for q in quests() if q.id == quest_id), None)


# ── Names and progress, read from the modes ────────────────────────────────

@functools.cache
def _names() -> dict[tuple[str, str, str], str]:
    """(kind, id, language) -> the name the mode shows. Language is "" for kinds that have none."""
    from code_coach.session import SOURCES
    from code_coach.weblab import CHALLENGES

    names: dict[tuple[str, str, str], str] = {}
    for s in SOURCES:
        for i, n in s.items():
            names[(s.key, i, "")] = n
    for c in CHALLENGES:
        names[("weblab", c.id, "")] = c.title
    return names


@functools.cache
def _workbook_pages(language: str) -> dict[str, dict]:
    """id -> {number, name, exercises: [ids]} for the pages offered in this language (the Workbook's own numbers).

    From `workbook.pages`, not `payload`: the payload runs every exercise's reference program, which a list of
    names does not need."""
    from code_coach.workbook import pages

    return {p.id: {"number": p.number, "name": p.name, "exercises": [e.id for e in p.exercises]}
            for p in pages(language)}


@functools.cache
def _brain_titles() -> dict[str, tuple[str, tuple[str, ...]]]:
    from code_coach import brain as b

    acts = b.ACTIVITIES if hasattr(b, "ACTIVITIES") else b.activities()
    return {a.id: (a.title, tuple(a.languages)) for a in acts}


def _brain_played() -> set[tuple[str, str]]:
    from code_coach import brain as b

    return {(r.get("activity", ""), r.get("language", "javascript")) for r in b._load()["results"]}


def name_of(o: Objective) -> str | None:
    """The objective's name as its mode shows it; None when it does not exist (a test holds that for every quest).

    The names are content, the same for the life of the process, so they are read once (functools.cache)."""
    if o.kind == "workbook":
        pages = _workbook_pages(o.language)
        p = pages.get(o.id)
        return f"p.{p['number']}: {p['name']}" if p else None
    if o.kind == "brain":
        titles = _brain_titles()
        t = titles.get(o.id)
        return t[0] if t and o.language in t[1] else None
    if o.kind == "concepts":
        from code_coach import concepts as c

        t = c.topic(o.id)
        return t.name if t and t.belongs_to(o.language) else None
    names = _names()
    return names.get((o.kind, o.id, ""))


def _done_checker(progress) -> Any:
    from code_coach.session import SOURCES
    from code_coach import weblab

    counts = {s.key: getattr(progress, s.counts_attr)() for s in SOURCES}
    solved = set(weblab.load()["solved"])
    played = _brain_played()
    from code_coach import concepts as c
    from code_coach.concepts import store as concept_store

    seen = set(concept_store.load()["seen"])
    wb_done: dict[str, set[str]] = {}

    def done(o: Objective) -> bool:
        if o.kind == "workbook":
            if o.language not in wb_done:
                wb_done[o.language] = set(progress.workbook_for(o.language))
            page = _workbook_pages(o.language).get(o.id)
            return bool(page) and all(e in wb_done[o.language] for e in page["exercises"])
        if o.kind == "brain":
            return (o.id, o.language) in played
        if o.kind == "weblab":
            return o.id in solved
        if o.kind == "concepts":
            t = c.topic(o.id)
            return bool(t) and all(c.question_key(t.id, q.ask) in seen for q in t.questions)
        return counts.get(o.kind, {}).get(o.id, 0) > 0

    return done


def _shown_language(o: Objective) -> str:
    """The language Go switches the app to: the objective's own, except a Concepts topic that is shown in every
    language (JSON, Git, history...), which opens in whatever language you are in."""
    if o.kind == "concepts":
        from code_coach import concepts as c

        t = c.topic(o.id)
        if t and not t.languages:
            return ""
    return o.language


def log(progress) -> dict[str, Any]:
    """The whole quest log: every quest, its chapters and objectives with names, done marks and the next one."""
    from code_coach.languages import get_language

    done = _done_checker(progress)
    out = []
    for q in quests():
        chapters = []
        next_up = None
        for ci, ch in enumerate(q.chapters):
            objectives = []
            for oi, o in enumerate(ch.objectives):
                d = done(o)
                lang = _shown_language(o)
                item = {
                    "key": f"{ci}.{oi}", "kind": o.kind, "kind_name": KIND_NAMES[o.kind], "id": o.id,
                    "language": lang,
                    "language_name": get_language(lang).name if lang else "",
                    "name": name_of(o) or o.id, "mode": MODES[o.kind], "done": d,
                }
                if not d and next_up is None:
                    next_up = item["key"]
                objectives.append(item)
            chapters.append({
                "name": ch.name, "blurb": ch.blurb, "objectives": objectives,
                "done": sum(1 for x in objectives if x["done"]), "total": len(objectives),
            })
        total = sum(c["total"] for c in chapters)
        finished = sum(c["done"] for c in chapters)
        current = next((i for i, c in enumerate(chapters) if c["done"] < c["total"]), len(chapters) - 1)
        out.append({
            "id": q.id, "title": q.title, "goal": q.goal, "blurb": q.blurb, "after": q.after,
            "chapters": chapters, "done": finished, "total": total, "current_chapter": current, "next": next_up,
        })
    return {"quests": out}
