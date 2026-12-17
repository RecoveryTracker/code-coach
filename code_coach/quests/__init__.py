"""Quests: goal-shaped paths through the app's existing material, shown as a quest log.

A quest is a goal ("Bug bounty hunter (web)") cut into chapters (Beginner, Building up, ...); a chapter is a list of
objectives, and an objective is ONE existing thing somewhere in the app: a Workbook page, a Brain Drills activity in a
language, a Magnets puzzle, an HTML & CSS question, a Web Lab challenge, a Bug Hunt... Nothing new is written here;
a quest is a hand-picked route through what is already there, so a beginner sees the first 25 pages and the first few
drills instead of everything at once.

Quests are FOUND BY FILE NAME: every `code_coach/quests/quest_*.py` with a `QUEST` (and an `ORDER`, lower first). A
module that fails to import is skipped and named in `LOAD_ERRORS` (a test holds it empty).

Progress is READ from what each mode already records - nothing is stored for quests themselves. Every objective
earns up to THREE checks (the user's design, 2026-12-16), and is done with all three:
- workbook   a check per third of the page's exercises solved, rounded up (20 exercises: 7, 14, 20)
- brain      a check per GOOD round of that activity in that language (brain_drills.json): one with no misses, or
             one whose misses were then retried until right ("cleared"); the THIRD check also needs at least one
             round with no misses on the first try (the user's rule, 2026-12-17)
- weblab     a flag is found once, so it earns all three (weblab.json)
- concepts   a check per third of the topic's questions revealed (concepts.json)
- any Session source key (forms, predict, magnets, styles, drills, errors, trace, bughunt, regex, puzzles, cases,
  flutter, react, tickets): a check per successful pass (its count), up to three.
"Next" is the first objective with no check yet. `history()` lists everything played, grouped like the log.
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
    "cases": "cases", "flutter": "flutter", "react": "react", "tickets": "tickets", "concepts": "concepts",
}

#: How an objective's kind is named on screen.
KIND_NAMES = {
    "workbook": "Workbook", "brain": "Brain Drills", "weblab": "Web Lab", "forms": "Forms", "predict": "Predict",
    "styles": "HTML & CSS", "drills": "Type it", "magnets": "Magnets", "errors": "Errors", "trace": "Trace",
    "bughunt": "Bug Hunt", "regex": "Regex", "puzzles": "Puzzles", "cases": "Case files", "flutter": "Flutter",
    "react": "React",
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
    """Workbook pages by id, a range "1-25" of page NUMBERS in that language's book, or one page number "69"."""
    out: list[Objective] = []
    for p in pages:
        if p.isdigit() or ("-" in p and p.replace("-", "").isdigit()):
            # By the page's own NUMBER, not its place in the list: some books skip numbers (C has no p.49-56).
            # One number ("69") is that page alone.
            lo, hi = (int(x) for x in (p.split("-") if "-" in p else (p, p)))
            out += [Objective("workbook", pid, language) for pid, page in _workbook_pages(language).items()
                    if lo <= page["number"] <= hi]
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


#: How many checkmarks an objective can earn.
MAX_CHECKS = 3


def thresholds(n: int) -> tuple[int, ...]:
    """How many of n things earn the 1st, 2nd and 3rd check: each third, rounded up (20 -> 7, 14, 20; 6 -> 2, 4, 6;
    1 -> 1, 1, 1). Nothing to do earns nothing."""
    if n <= 0:
        return ()
    return tuple(-(-n * k // MAX_CHECKS) for k in range(1, MAX_CHECKS + 1))


def checks_for(done: int, n: int) -> int:
    """Checks for `done` of `n`: one per third reached."""
    return sum(1 for t in thresholds(n) if done >= t)


def brain_checks(perfect: int, fixed: int) -> int:
    """Checks for a Brain Drills activity: one per round with no misses (`perfect`) or whose misses were all retried
    until right (`fixed`), up to three - but the third only once some round was perfect on the first try."""
    return min(perfect + fixed, MAX_CHECKS if perfect else MAX_CHECKS - 1)


class _Reader:
    """What each mode has recorded, read once, answering for any objective: how many checks (0-3), whether it has
    been touched at all, and when it was last played ("" when the mode keeps no date).

    - workbook  a check per third of the page's exercises solved; no dates are kept for exercises
    - brain     `brain_checks`: good rounds (perfect, or misses fixed); the third needs a perfect one
    - concepts  a check per third of the topic's questions revealed
    - weblab    a flag is captured once, so it earns all three
    - every Session source (forms, predict, magnets...): a check per successful pass (its count), up to three
    """

    def __init__(self, progress) -> None:
        from code_coach import concepts as c, weblab
        from code_coach import brain as b
        from code_coach.concepts import store as concept_store
        from code_coach.session import SOURCES

        self.progress = progress
        self.counts = {s.key: getattr(progress, s.counts_attr)() for s in SOURCES}
        self.lasts = {s.key: getattr(progress, s.last_attr)() for s in SOURCES}
        self.solved: dict[str, str] = dict(weblab.load()["solved"])
        self.rounds: dict[tuple[str, str], int] = {}
        self.perfect: dict[tuple[str, str], int] = {}
        self.fixed: dict[tuple[str, str], int] = {}
        self.brain_last: dict[tuple[str, str], str] = {}
        for r in b._load()["results"]:
            key = (str(r.get("activity", "")), str(r.get("language", "javascript")))
            self.rounds[key] = self.rounds.get(key, 0) + 1
            if int(r.get("errors", 0) or 0) == 0:
                self.perfect[key] = self.perfect.get(key, 0) + 1
            elif r.get("cleared"):
                self.fixed[key] = self.fixed.get(key, 0) + 1
            self.brain_last[key] = max(self.brain_last.get(key, ""), str(r.get("day", "")))
        self.seen: dict[str, str] = concept_store.load()["seen"]
        self._c = c
        self._wb: dict[str, set[str]] = {}

    def _workbook(self, language: str) -> set[str]:
        if language not in self._wb:
            self._wb[language] = set(self.progress.workbook_for(language))
        return self._wb[language]

    def _concept_seen(self, topic_id: str) -> tuple[int, int, str]:
        t = self._c.topic(topic_id)
        if not t:
            return 0, 0, ""
        days = [self.seen[k] for k in (self._c.question_key(t.id, q.ask) for q in t.questions) if k in self.seen]
        return len(days), len(t.questions), max(days, default="")

    def solved_on(self, o: Objective) -> tuple[int, int]:
        """(exercises solved, exercises on the page) for a Workbook objective."""
        page = _workbook_pages(o.language).get(o.id)
        if not page:
            return 0, 0
        mine = self._workbook(o.language)
        return sum(1 for e in page["exercises"] if e in mine), len(page["exercises"])

    def checks(self, o: Objective) -> int:
        if o.kind == "workbook":
            return checks_for(*self.solved_on(o))
        if o.kind == "brain":
            return brain_checks(self.perfect.get((o.id, o.language), 0), self.fixed.get((o.id, o.language), 0))
        if o.kind == "weblab":
            return MAX_CHECKS if o.id in self.solved else 0
        if o.kind == "concepts":
            seen, total, _ = self._concept_seen(o.id)
            return checks_for(seen, total)
        return min(self.counts.get(o.kind, {}).get(o.id, 0), MAX_CHECKS)

    def touched(self, o: Objective) -> bool:
        """Played at all - even a page with one exercise solved, or a round with misses."""
        if o.kind == "workbook":
            return self.solved_on(o)[0] > 0
        if o.kind == "brain":
            return self.rounds.get((o.id, o.language), 0) > 0
        if o.kind == "concepts":
            return self._concept_seen(o.id)[0] > 0
        return self.checks(o) > 0

    def last(self, o: Objective) -> str:
        if o.kind == "brain":
            return self.brain_last.get((o.id, o.language), "")
        if o.kind == "weblab":
            return self.solved.get(o.id, "")
        if o.kind == "concepts":
            return self._concept_seen(o.id)[2]
        if o.kind == "workbook":
            return ""
        return str(self.lasts.get(o.kind, {}).get(o.id, "") or "")

    def everything_touched(self) -> list[Objective]:
        """Every item played anywhere in the app, as objectives (for History's "Elsewhere")."""
        out: list[Objective] = []
        for language in sorted(getattr(self.progress, "workbook_done", {}) or {}):
            mine = self._workbook(language)
            if not mine:
                continue
            try:
                pages = _workbook_pages(language)
            except Exception:  # noqa: BLE001 - a language whose book is gone has nothing to list
                continue
            out += [Objective("workbook", pid, language) for pid, p in pages.items()
                    if any(e in mine for e in p["exercises"])]
        titles = _brain_titles()
        out += [Objective("brain", a, lang) for (a, lang) in sorted(self.rounds)
                if a in titles and lang in titles[a][1]]
        for t in self._c.topics():
            if self._concept_seen(t.id)[0]:
                out.append(Objective("concepts", t.id, t.languages[0] if t.languages else ""))
        out += [Objective("weblab", i) for i in sorted(self.solved)]
        for kind, counts in self.counts.items():
            out += [Objective(kind, i) for i, n in sorted(counts.items()) if n > 0]
        return out


def _done_checker(progress) -> Any:
    """True when an objective has all its checks (kept for callers that only need yes or no)."""
    reader = _Reader(progress)
    return lambda o: reader.checks(o) >= MAX_CHECKS


def _shown_language(o: Objective) -> str:
    """The language Go switches the app to: the objective's own, except a Concepts topic that is shown in every
    language (JSON, Git, history...), which opens in whatever language you are in."""
    if o.kind == "concepts":
        from code_coach import concepts as c

        t = c.topic(o.id)
        if t and not t.languages:
            return ""
    return o.language


def _item(o: Objective, reader: _Reader, key: str) -> dict[str, Any]:
    from code_coach.languages import get_language

    lang = _shown_language(o)
    checks = reader.checks(o)
    item = {
        "key": key, "kind": o.kind, "kind_name": KIND_NAMES[o.kind], "id": o.id,
        "language": lang,
        "language_name": get_language(lang).name if lang else "",
        "name": _display_name(o) or o.id, "mode": MODES[o.kind],
        "checks": checks, "done": checks >= MAX_CHECKS,
    }
    if o.kind == "workbook":
        item["solved"], item["of"] = reader.solved_on(o)
    return item


def _display_name(o: Objective) -> str | None:
    if o.kind == "concepts" and not o.language:
        from code_coach import concepts as c

        t = c.topic(o.id)
        return t.name if t else None
    return name_of(o)


def log(progress) -> dict[str, Any]:
    """The whole quest log: every quest, its chapters and objectives with names, checks and the next one.

    An objective earns up to three checks; it is DONE with all three. "Next" is the first objective with no check
    yet (you move on after a first pass, and come back for the rest). A quest is complete when everything is done.
    """
    reader = _Reader(progress)
    out = []
    for q in quests():
        chapters = []
        next_up = None
        for ci, ch in enumerate(q.chapters):
            objectives = []
            for oi, o in enumerate(ch.objectives):
                item = _item(o, reader, f"{ci}.{oi}")
                if item["checks"] == 0 and next_up is None:
                    next_up = item["key"]
                objectives.append(item)
            chapters.append({
                "name": ch.name, "blurb": ch.blurb, "objectives": objectives,
                "done": sum(1 for x in objectives if x["done"]), "total": len(objectives),
                "checks": sum(x["checks"] for x in objectives), "max_checks": MAX_CHECKS * len(objectives),
            })
        total = sum(c["total"] for c in chapters)
        finished = sum(c["done"] for c in chapters)
        if next_up is None:  # every objective started: point at the first one still short of three checks
            next_up = next((o["key"] for c in chapters for o in c["objectives"] if not o["done"]), None)
        current = int(next_up.split(".")[0]) if next_up else len(chapters) - 1
        out.append({
            "id": q.id, "title": q.title, "goal": q.goal, "blurb": q.blurb, "after": q.after,
            "chapters": chapters, "done": finished, "total": total, "current_chapter": current, "next": next_up,
            "checks": sum(c["checks"] for c in chapters), "max_checks": sum(c["max_checks"] for c in chapters),
        })
    return {"quests": out, "max_checks": MAX_CHECKS}


def history(progress) -> dict[str, Any]:
    """What has been played, grouped like the quest log: each quest's chapters with only the objectives you have
    touched, then "Elsewhere" for everything played that no quest names. Each item carries its checks and the day it
    was last played ("" when the mode keeps no date), newest first within a group."""
    reader = _Reader(progress)
    in_quests: set[tuple[str, str, str]] = set()
    groups = []

    def newest_first(items: list[dict]) -> list[dict]:
        return sorted(items, key=lambda x: x["last"], reverse=True)  # stable: undated keep their order

    for q in quests():
        chapters = []
        for ci, ch in enumerate(q.chapters):
            items = []
            for oi, o in enumerate(ch.objectives):
                in_quests.add((o.kind, o.id, _shown_language(o)))  # a shared topic matches in any language
                if reader.touched(o):
                    items.append({**_item(o, reader, f"{ci}.{oi}"), "last": reader.last(o)})
            if items:
                chapters.append({"name": ch.name, "objectives": newest_first(items)})
        if chapters:
            groups.append({"id": q.id, "title": q.title, "chapters": chapters})

    elsewhere: dict[str, list[dict]] = {}
    for i, o in enumerate(reader.everything_touched()):
        if (o.kind, o.id, _shown_language(o)) in in_quests:
            continue
        item = {**_item(o, reader, f"e.{i}"), "last": reader.last(o)}
        elsewhere.setdefault(KIND_NAMES[o.kind], []).append(item)
    if elsewhere:
        groups.append({"id": "", "title": "Elsewhere", "chapters": [
            {"name": name, "objectives": newest_first(items)} for name, items in sorted(elsewhere.items())]})
    return {"groups": groups, "max_checks": MAX_CHECKS}
