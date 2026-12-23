"""What you have broken: `breakit.json` beside the progress file.

    {"<round id>": {"tries": n, "hinted": [crack], "shown": [crack],
                    "found": {crack: {"day": ..., "size": n, "call": "..."}}}}
A crack you asked to be shown is finished but never counts as found.
"""

from __future__ import annotations

import datetime
import json
import os
from pathlib import Path
from typing import Any

from code_coach.breakit import KIT, Round, cracks_opened, read_input, rounds, show_call, size
from code_coach.breakit.run import run_one


def _path() -> Path:
    from code_coach.progress.store import active_store

    return active_store().path.with_name("breakit.json")


def load() -> dict[str, dict[str, Any]]:
    from code_coach.momentum.engine import read_state

    return read_state(_path(), lambda d: d if isinstance(d, dict) else None, dict, "breakit")


def _save(data: dict[str, Any]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def _record(data: dict[str, Any], r: Round) -> dict[str, Any]:
    rec = data.get(r.id)
    rec = rec if isinstance(rec, dict) else {}
    ids = {c.id for c in r.cracks}
    found = rec.get("found") if isinstance(rec.get("found"), dict) else {}
    clean = {"tries": rec["tries"] if isinstance(rec.get("tries"), int) else 0,
             "found": {k: v for k, v in found.items() if k in ids and isinstance(v, dict)}}
    for key in ("hinted", "shown"):
        clean[key] = [x for x in rec.get(key) or [] if x in ids]
    data[r.id] = clean
    return clean


def round_payload(r: Round, data: dict[str, Any] | None = None) -> dict[str, Any]:
    """A round for the screen. A crack not finished says nothing but its hint, and only once asked for."""
    rec = _record(load() if data is None else data, r)
    cracks = []
    for c in r.cracks:
        found, shown = rec["found"].get(c.id), c.id in rec["shown"]
        item: dict[str, Any] = {"state": "found" if found else "shown" if shown else "open",
                                "hint": c.hint if c.id in rec["hinted"] else ""}
        if found or shown:
            item |= {"title": c.title, "why": c.why, "kit": KIT[c.kit][0], "best": size(c.smallest)}
            item |= {"size": found["size"], "call": found["call"]} if found else {
                "size": 0, "call": show_call(r, c.smallest)}
        cracks.append(item)
    hidden = r.sealed and not rec["found"] and not rec["shown"]
    return {"id": r.id, "title": r.title, "language": r.language, "level": r.level, "name": r.name,
            "params": list(r.params), "promise": r.promise, "send": r.send, "sealed": r.sealed,
            "code": "" if hidden else r.code, "tries": rec["tries"], "cracks": cracks}


def overview(language: str) -> dict[str, Any]:
    from code_coach.gotchas import langs

    data = load()
    used = {r.crack(c).kit for r in rounds() for c in _record(data, r)["found"]}
    return {"language": language, "syntax": langs.syntax_payload().get(language),
            "rounds": [round_payload(r, data) for r in rounds() if r.language == language],
            "kit": [{"name": name, "tip": tip if k in used else "", "found": k in used}
                    for k, (name, tip) in KIT.items()]}


def attempt(r: Round, text: str) -> dict[str, Any]:
    """Run what was typed and remember it. Raises BadInput for an input the promise does not cover."""
    args = read_input(r, text)
    result = run_one(r, args)
    data = load()
    rec = _record(data, r)
    rec["tries"] += 1
    n, call = size(args), show_call(r, args)
    opened = cracks_opened(r, args) if result.broke else []
    new, smaller = [], []
    for c in opened:
        if c.id in rec["shown"]:
            continue
        old = rec["found"].get(c.id)
        if old is None:
            new.append(c.id)
            rec["found"][c.id] = {"day": datetime.date.today().isoformat(), "size": n, "call": call}
        elif n < old["size"]:
            smaller.append(c.id)
            rec["found"][c.id] = {**old, "size": n, "call": call}
    _save(data)
    return {"broke": result.broke, "how": result.how, "got": result.got, "want": result.want, "call": call, "size": n,
            "new": new, "smaller": [r.crack(c).title for c in smaller], "titles": [c.title for c in opened],
            "round": round_payload(r, data)}


def _next_open(r: Round, rec: dict[str, Any], hinted: bool):
    return next((c for c in r.cracks if c.id not in rec["found"] and c.id not in rec["shown"]
                 and (c.id in rec["hinted"]) == hinted), None)


def hint(r: Round) -> dict[str, Any]:
    """The hint for the next crack still open."""
    data = load()
    rec = _record(data, r)
    c = _next_open(r, rec, hinted=False)
    if c:
        rec["hinted"].append(c.id)
        _save(data)
    return round_payload(r, data)


def reveal(r: Round) -> dict[str, Any]:
    """Show a crack you have had the hint for. It is finished, but it never counts as found."""
    data = load()
    rec = _record(data, r)
    c = _next_open(r, rec, hinted=True)
    if c:
        rec["shown"].append(c.id)
        _save(data)
    return round_payload(r, data)
