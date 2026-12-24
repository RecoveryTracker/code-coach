"""Bash, run inside a wall.

Every other language here runs with the server's own privileges, which is fine for a program that adds up numbers.
Bash is the language whose beginner mistakes delete files (a cleanup line with an empty variable in it), so a script
never gets near the real ones: it runs under bubblewrap (`bwrap`), which gives it

  - a throwaway home in memory, with a fresh copy of the practice folder as the working folder,
  - the system's programs read-only, and nothing else of this computer (no home folder, no /etc, no network),
  - its own process space, killed whole when the script ends or runs out of time.

There is no fallback: where bubblewrap is missing or not allowed (Windows, macOS, a locked-down Linux), Bash is not run
at all, and `missing()` says so. Never add a "run it anyway" path.
"""

from __future__ import annotations

import functools
import subprocess
import sys
from pathlib import Path

#: The sample files every script starts with. Copied fresh for each run, so nothing a script does to them lasts.
PRACTICE = Path(__file__).with_name("practice")
#: Where the script finds itself.
WORKDIR = "/home/learner/practice"
#: What an error message calls the script.
SCRIPT = "/box/script.sh"

#: At most this much of what a script prints leaves the box: `yes` would otherwise fill the server's memory.
MAX_BYTES = 200_000

# stdout goes through `head` and stderr through a file, so both are capped and neither is lost; the script's own exit
# status is what comes back. `ulimit -u` caps how many processes the box may start.
_WRAPPER = f"""
cp -r /box/practice/. . || exit 125
ulimit -u 128
bash {SCRIPT} 2>/tmp/.err | head -c {MAX_BYTES}
status=${{PIPESTATUS[0]}}
head -c {MAX_BYTES} /tmp/.err >&2
exit "$status"
"""


def _wall(bwrap: str) -> list[str]:
    return [
        bwrap, "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
        "--ro-bind", "/usr", "/usr",
        "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--ro-bind-try", "/etc/alternatives", "/etc/alternatives",  # Debian's awk is a link through here
        "--proc", "/proc", "--dev", "/dev",
        "--size", str(16 << 20), "--tmpfs", "/tmp",
        "--size", str(16 << 20), "--tmpfs", "/home/learner",
        "--dir", WORKDIR, "--chdir", WORKDIR, "--hostname", "practice",
        "--setenv", "PATH", "/usr/bin", "--setenv", "HOME", "/home/learner", "--setenv", "USER", "learner",
        "--setenv", "LC_ALL", "C.UTF-8", "--setenv", "TZ", "UTC", "--setenv", "TERM", "dumb",
    ]


def argv(script: Path, bwrap: str) -> list[str]:
    """The command that runs `script` inside the wall."""
    return [*_wall(bwrap), "--ro-bind", str(PRACTICE), "/box/practice", "--ro-bind", str(script), SCRIPT,
            "/usr/bin/bash", "-c", _WRAPPER]


@functools.lru_cache(maxsize=4)
def _works(bwrap: str) -> bool:
    """Whether bubblewrap can really build the box here (some systems install it and forbid what it needs)."""
    try:
        done = subprocess.run([*_wall(bwrap), "/usr/bin/bash", "-c", "exit 0"], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return done.returncode == 0


def find() -> str | None:
    """bubblewrap's path, if Bash can be run safely on this computer."""
    from code_coach.engine import _which

    if not sys.platform.startswith("linux"):
        return None
    bwrap = _which("bwrap")
    return bwrap if bwrap and _works(bwrap) else None


def missing() -> str:
    """Why Bash cannot be run here, or "" when it can."""
    if find():
        return ""
    if not sys.platform.startswith("linux"):
        return ("Bash practice needs Linux: scripts only ever run walled off from your own files, and that uses "
                "bubblewrap.")
    return ("Bash practice needs bubblewrap (the `bwrap` command), which keeps scripts away from your own files. "
            "Install the bubblewrap package, then try Run again.")


@functools.cache
def files() -> dict[str, str]:
    """The practice folder as {path: contents}, for the exercises' own arithmetic and for the screen."""
    return {p.relative_to(PRACTICE).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(PRACTICE.rglob("*")) if p.is_file()}
