"""Web Lab: break a deliberately vulnerable little shop (Bramble Books, site.py) the way bug bounty hunters do.

Hacker101-style practice for HackerOne: read the page source, the headers and the minified JavaScript, tamper with
cookies and requests, and try XSS, SQL injection, IDOR and path traversal. Each bug hides a flag; the Web Lab tab
checks it and then explains why it worked, the fix, and how it shows up in real reports.

- The lab is its own process on 127.0.0.1:8780 (its own origin, so injected script never reaches Code Coach),
  started by `ensure_running()` when the tab asks, and left running like the app's other servers
  (tools/launch/stop.ps1 stops it).
- `weblab.json` beside the progress file keeps the flag secret, what is solved (and when) and how many hints each
  challenge has shown. The secret makes the flags differ per install.
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

from code_coach.weblab.challenges import BY_ID, CHALLENGES, SKILLS, Challenge
from code_coach.weblab.flags import flag, new_secret, proof_nonce, same_flag

ROOT = Path(__file__).resolve().parents[2]


def lab_port() -> int:
    return int(os.environ.get("CODE_COACH_WEBLAB_PORT") or 8780)


def lab_url() -> str:
    return f"http://127.0.0.1:{lab_port()}"


# ── weblab.json ─────────────────────────────────────────────────────────────

def _path() -> Path:
    from code_coach.progress.store import active_store

    return active_store().path.with_name("weblab.json")


def load() -> dict[str, Any]:
    try:
        data = json.loads(_path().read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError
    except (OSError, ValueError):
        data = {}
    changed = False
    if not isinstance(data.get("secret"), str) or len(data["secret"]) < 16:
        data["secret"] = new_secret()
        changed = True
    for key in ("solved", "hints"):
        if not isinstance(data.get(key), dict):
            data[key] = {}
            changed = True
    if changed:
        save(data)
    return data


def save(data: dict[str, Any]) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(tmp, path)


# ── what the tab sees ───────────────────────────────────────────────────────

def challenge_payload(c: Challenge, data: dict[str, Any]) -> dict[str, Any]:
    shown = max(0, min(3, int(data["hints"].get(c.id, 0) or 0)))
    solved = data["solved"].get(c.id, "")
    out: dict[str, Any] = {
        "id": c.id, "title": c.title, "level": c.level, "skill": c.skill, "start": c.start, "brief": c.brief,
        "hints": list(c.hints[:shown]), "hints_total": len(c.hints), "solved": bool(solved), "solved_on": solved,
    }
    if solved:
        out.update(why=c.why, fix=c.fix, h1=c.h1)
    return out


def overview() -> dict[str, Any]:
    data = load()
    return {
        "url": lab_url(),
        "running": is_running(data["secret"]),
        "skills": [{"id": k, "name": v} for k, v in SKILLS.items()],
        "challenges": [challenge_payload(c, data) for c in CHALLENGES],
        "solved": sum(1 for c in CHALLENGES if data["solved"].get(c.id)),
    }


def reveal_hint(cid: str) -> dict[str, Any]:
    c = BY_ID[cid]
    data = load()
    data["hints"][cid] = min(len(c.hints), int(data["hints"].get(cid, 0) or 0) + 1)
    save(data)
    return challenge_payload(c, data)


def submit_flag(cid: str, given: str, today: str | None = None) -> dict[str, Any]:
    """Right: marked solved (the first day is kept). Wrong: says so, and names the challenge if it is another's flag."""
    c = BY_ID[cid]
    data = load()
    right = same_flag(given, flag(data["secret"], cid))
    note = ""
    first = False
    if right:
        if not data["solved"].get(cid):
            data["solved"][cid] = today or date.today().isoformat()
            first = True
            save(data)
    else:
        other = next((o for o in CHALLENGES if o.id != cid and same_flag(given, flag(data["secret"], o.id))), None)
        if other is not None:
            note = f"That is a real flag - for “{other.title}”. Enter it there."
        elif "FLAG{" not in given.upper():
            note = "Flags look like FLAG{...} - copy the whole thing, braces included."
        else:
            note = "Not this challenge's flag."
    return {"right": right, "first": first, "note": note, "challenge": challenge_payload(c, data)}


# ── the lab process ─────────────────────────────────────────────────────────

def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _ask(path: str, timeout: float = 1.5) -> int:
    """The lab's status code for a GET (0 when nothing answers). Never through a proxy."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(lab_url() + path, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (OSError, ValueError):
        return 0


def is_running(secret: str) -> bool:
    """OUR lab, with OUR secret: its proof route answers 404 (right token, no injection) rather than 403."""
    if not _port_open(lab_port()):
        return False
    return _ask(f"/__proof?n={proof_nonce(secret)}&page=/") == 404


def ensure_running() -> dict[str, Any]:
    data = load()
    secret = data["secret"]
    if is_running(secret):
        return {"ok": True, "url": lab_url(), "started": False}
    if _port_open(lab_port()):
        stale = data.get("pid")
        if stale and _ask(f"/__proof?n=x&page=/") == 403:
            # A lab from an older secret (weblab.json was replaced): stop it and start ours.
            _kill(int(stale))
            for _ in range(20):
                if not _port_open(lab_port()):
                    break
                time.sleep(0.1)
        if _port_open(lab_port()):
            return {"ok": False, "url": lab_url(),
                    "error": f"Something else is using port {lab_port()}, so the lab cannot start there."}
    env = {k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP", "PYTHONPATH")}
    env.update(WEBLAB_SECRET=secret, WEBLAB_PORT=str(lab_port()), PYTHONUNBUFFERED="1")
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    proc = subprocess.Popen(
        [sys.executable, "-m", "code_coach.weblab.site"], cwd=str(ROOT), env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=flags, start_new_session=os.name != "nt",
    )
    data["pid"] = proc.pid
    save(data)
    for _ in range(50):
        if is_running(secret):
            return {"ok": True, "url": lab_url(), "started": True}
        if proc.poll() is not None:
            break
        time.sleep(0.1)
    return {"ok": False, "url": lab_url(), "error": "The lab did not start. Try again, or restart the app."}


def _kill(pid: int) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, timeout=10)
        else:
            os.kill(pid, 15)
    except (OSError, subprocess.SubprocessError):
        pass


def reset_site() -> bool:
    """Put the shop back as it started (the reviews you posted go). Progress is not touched."""
    req = urllib.request.Request(lab_url() + "/reset", method="POST", data=b"")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=3) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False
