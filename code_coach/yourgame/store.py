"""Your game's save: yourgame.json beside the progress file.

{"current": "dodge", "games": {"dodge": {"name", "code", "hand": [ids], "help": {mod: "hint" | "shown"},
 "mods": [{"id", "title", "day"}], "versions": [{"n", "title", "day", "code"}]}}}

A version is kept each time a mod is finished, so a program that got broken can always go back.
"""

from __future__ import annotations

import threading
from datetime import date

from code_coach import yourgame as yg
from code_coach.momentum.engine import _write_json, read_state

HAND = 3
#: Versions kept besides the first (the starter itself).
VERSIONS = 40
MAX_CODE = 60_000

_lock = threading.RLock()


class Refused(ValueError):
    """What was asked cannot be done; the words are for the screen."""


def _path():
    from code_coach.progress.store import active_store  # looked up late: the tests move it

    return active_store().path.with_name("yourgame.json")


def _clean_game(starter_id: str, raw) -> dict | None:
    s = yg.starter(starter_id)
    if s is None or not isinstance(raw, dict) or not isinstance(raw.get("code"), str):
        return None

    def rows(key, *texts):
        found = raw.get(key)
        return [r for r in found if isinstance(r, dict) and all(isinstance(r.get(t), str) for t in texts)] \
            if isinstance(found, list) else []

    hand, help_ = raw.get("hand"), raw.get("help")
    versions = [v for v in rows("versions", "title", "day", "code") if isinstance(v.get("n"), int)]
    return {
        "name": raw["name"] if isinstance(raw.get("name"), str) and raw["name"].strip() else s.name,
        "code": raw["code"],
        "hand": [m for m in hand if isinstance(m, str) and yg.mod(s, m)] if isinstance(hand, list) else [],
        "help": {k: v for k, v in help_.items() if v in ("hint", "shown")} if isinstance(help_, dict) else {},
        "mods": rows("mods", "id", "title", "day"),
        "versions": versions or [_version(0, "The starter", s.code)],
    }


def _version(n: int, title: str, code: str) -> dict:
    return {"n": n, "title": title, "day": date.today().isoformat(), "code": code}


def load() -> dict:
    data = read_state(_path(), lambda d: d if isinstance(d, dict) else None, dict, "yourgame")
    games = data.get("games")
    clean = {k: _clean_game(k, v) for k, v in games.items()} if isinstance(games, dict) else {}
    clean = {k: v for k, v in clean.items() if v}
    current = data.get("current")
    return {"current": current if current in clean else next(iter(clean), ""), "games": clean}


def _save(data: dict) -> None:
    _write_json(_path(), data)


def _open(data: dict) -> tuple[yg.Starter, dict]:
    s = yg.starter(data["current"])
    if s is None:
        raise Refused("Pick a starter first.")
    return s, data["games"][s.id]


def _left(s: yg.Starter, game: dict) -> list[yg.Mod]:
    done = {m["id"] for m in game["mods"]}
    return [m for m in s.mods if m.id not in done and set(m.needs) <= done]


def _fill(s: yg.Starter, game: dict) -> None:
    """Keep the cards in the hand that can still be played, and deal new ones up to three."""
    left = [m.id for m in _left(s, game)]
    hand = [m for m in game["hand"] if m in left]
    game["hand"] = (hand + [m for m in left if m not in hand])[:HAND]


def _card(s: yg.Starter, game: dict, mod_id: str) -> dict:
    m = yg.mod(s, mod_id)
    asked = game["help"].get(m.id, "")
    return {
        "id": m.id, "title": m.title, "level": m.level, "teaches": m.teaches, "goal": m.goal,
        "hint": m.hint if asked else "",
        "edits": [{"how": e.how, "line": e.line, "code": e.code} for e in m.edits] if asked == "shown" else [],
    }


def overview() -> dict:
    with _lock:
        data = load()
        out = {"current": data["current"], "game": None, "starters": []}
        for s in yg.starters():
            game = data["games"].get(s.id)
            made = len(game["mods"]) if game else 0
            out["starters"].append({
                "id": s.id, "name": s.name, "blurb": s.blurb, "controls": s.controls, "code": s.code,
                "mine": game["name"] if game else "", "mods": made, "stage": yg.stage(made)[0], "cards": len(s.mods),
            })
        if data["current"]:
            s, game = _open(data)
            _fill(s, game)
            name, more = yg.stage(len(game["mods"]))
            out["game"] = {
                "starter": s.id, "name": game["name"], "code": game["code"], "controls": s.controls,
                "names": list(s.names), "stage": name, "to_next": more, "mods": game["mods"],
                "hand": [_card(s, game, m) for m in game["hand"]],
                "more_cards": len(_left(s, game)) > HAND,
                "versions": [{k: v[k] for k in ("n", "title", "day")} for v in reversed(game["versions"])],
            }
        return out


def pick(starter_id: str, name: str = "") -> dict:
    """Start a game from a starter, or go back to the one already begun from it."""
    with _lock:
        s = yg.starter(starter_id)
        if s is None:
            raise Refused("There is no such starter.")
        data = load()
        if s.id not in data["games"]:
            data["games"][s.id] = _clean_game(s.id, {"name": name.strip()[:40], "code": s.code})
        data["current"] = s.id
        _save(data)
        return overview()


def _code(code: str) -> str:
    if len(code) > MAX_CODE:
        raise Refused("That is more code than Your game can keep.")
    return code


def save(starter_id: str, code: str) -> dict:
    """Keep the code as typed. It names its game, so a late save never lands in another one."""
    with _lock:
        data = load()
        if starter_id not in data["games"]:
            raise Refused("Pick a starter first.")
        data["games"][starter_id]["code"] = _code(code)
        _save(data)
        return {"ok": True}


def rename(name: str) -> dict:
    with _lock:
        data = load()
        s, game = _open(data)
        game["name"] = name.strip()[:40] or s.name
        _save(data)
        return overview()


def deal() -> dict:
    """Swap the hand for the next cards; the ones put back come round again."""
    with _lock:
        data = load()
        s, game = _open(data)
        _fill(s, game)
        left = [m.id for m in _left(s, game)]
        if len(left) > HAND:
            at = left.index(game["hand"][-1]) + 1
            game["hand"] = (left[at:] + left[:at])[:HAND]
            _save(data)
        return overview()


def ask(mod_id: str) -> dict:
    """The hint first; asked again, one way to do it."""
    with _lock:
        data = load()
        s, game = _open(data)
        if yg.mod(s, mod_id) is None:
            raise Refused("There is no such card.")
        game["help"][mod_id] = "shown" if game["help"].get(mod_id) else "hint"
        _save(data)
        return overview()


def _keep(game: dict, mod_id: str, title: str, code: str) -> None:
    game["code"] = code
    game["mods"].append({"id": mod_id, "title": title, "day": date.today().isoformat()})
    _add_version(game, title, code)


def _add_version(game: dict, title: str, code: str) -> None:
    first, rest = game["versions"][:1], game["versions"][1:]
    rest.append(_version(game["versions"][-1]["n"] + 1, title, code))
    game["versions"] = first + rest[-VERSIONS:]


def finish(starter_id: str, mod_id: str, code: str) -> dict:
    """Play the check. `new` is true the first time a card passes; `pays` unless you were shown how."""
    s = yg.starter(starter_id)
    m = yg.mod(s, mod_id) if s else None
    if m is None:
        raise Refused("There is no such card.")
    save(starter_id, code)
    got = yg.check_mod(s, m, code)  # outside the lock: it takes a moment
    new = pays = False
    with _lock:
        data = load()
        game = data["games"][starter_id]
        if got.passed and mod_id not in {d["id"] for d in game["mods"]}:
            new, pays = True, game["help"].get(mod_id) != "shown"
            _keep(game, mod_id, m.title, code)
            _fill(s, game)
            _save(data)
        return {"passed": got.passed, "message": got.message, "new": new, "pays": pays, "state": overview()}


def own_idea(starter_id: str, title: str, code: str) -> dict:
    """A mod you thought of yourself: it only has to change the code and still run."""
    title = title.strip()[:60]
    s = yg.starter(starter_id)
    if s is None:
        raise Refused("Pick a starter first.")
    if not title:
        raise Refused("Say what your mod does first.")
    save(starter_id, code)
    if code.split() == load()["games"][starter_id]["versions"][-1]["code"].split():
        raise Refused("The code is the same as your last version.")
    got = yg.healthy(s, code)
    with _lock:
        data = load()
        game = data["games"][starter_id]
        if got.passed:
            _keep(game, f"own-{game['versions'][-1]['n'] + 1}", title, code)
            _save(data)
        return {"passed": got.passed, "message": got.message, "new": got.passed, "pays": got.passed,
                "state": overview()}


def restore(n: int) -> dict:
    """Go back to a version's code. Finished mods stay finished, and code no version holds yet becomes one."""
    with _lock:
        data = load()
        _, game = _open(data)
        found = next((v for v in game["versions"] if v["n"] == n), None)
        if found is None:
            raise Refused("That version is gone.")
        if all(v["code"] != game["code"] for v in game["versions"]):
            _add_version(game, "Before going back", game["code"])
        game["code"] = found["code"]
        _save(data)
        return overview()
