"""What you have done with the Concepts questions: seen (answer revealed), had (you said you knew it), again (not yet).

`concepts.json` beside the progress file (so the tests' sandbox redirect covers it):
    {"seen": {key: day}, "had": {key: day}, "again": {key: day}}
A question's key is `concepts.question_key(topic, ask)`, made from its words, so adding or reordering questions never
moves anyone's marks onto another question. "had" and "again" are your latest verdict: setting one clears the other.
Quests read `seen` (a topic is done when every question in it was revealed).
"""

from __future__ import annotations

import datetime
import json
import os
from pathlib import Path
from typing import Any

VERDICTS = ("seen", "had", "again")


def _path() -> Path:
    from code_coach.progress.store import active_store

    return active_store().path.with_name("concepts.json")


def load() -> dict[str, dict[str, str]]:
    try:
        data = json.loads(_path().read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError
    except (OSError, ValueError):
        data = {}
    return {v: {str(k): str(d) for k, d in (data.get(v) or {}).items()} if isinstance(data.get(v), dict) else {}
            for v in VERDICTS}


def _save(data: dict[str, Any]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def mark(key: str, verdict: str) -> dict[str, list[str]]:
    """Record a verdict on a question. "had" and "again" also count as seen. Raises KeyError for an unknown key and
    ValueError for an unknown verdict."""
    from code_coach.concepts import all_keys

    if verdict not in VERDICTS:
        raise ValueError(verdict)
    if key not in all_keys():
        raise KeyError(key)
    data = load()
    today = datetime.date.today().isoformat()
    data["seen"].setdefault(key, today)
    if verdict == "had":
        data["had"][key] = today
        data["again"].pop(key, None)
    elif verdict == "again":
        data["again"][key] = today
        data["had"].pop(key, None)
    _save(data)
    return summary(data)


def summary(data: dict[str, dict[str, str]] | None = None) -> dict[str, list[str]]:
    data = load() if data is None else data
    return {v: sorted(data[v]) for v in VERDICTS}
