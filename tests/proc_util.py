"""Process checks the tests share, on Windows and on Linux/macOS (2026-12-17: they used `tasklist`, Windows only).

No third-party package: psutil is not a dependency.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def pid_alive(pid: int) -> bool:
    """Whether a process with this id is still running. A zombie (exited, not yet reaped) counts as gone."""
    if sys.platform == "win32":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:  # it exists, but belongs to someone else
        return True
    stat = Path(f"/proc/{pid}/stat")
    if stat.exists():
        try:
            # "pid (name) S ...": the state letter follows the closing bracket of the name.
            return stat.read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except (OSError, IndexError):
            return True
    return True


def command_lines() -> list[str]:
    """The command line of every running process (for spotting a left-behind server by name)."""
    if sys.platform == "win32":
        out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    else:
        out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
    return out.splitlines()
