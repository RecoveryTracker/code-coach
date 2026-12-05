"""pathlib Without Touching Files: a passive deck. Only pure paths are run here (no real files).
Every `output` was worked out by hand and tests/test_slides.py runs each `code` for real."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 96

DECK = Deck(
    id="py-pathlib",
    title="pathlib Without Touching Files",
    language="python",
    blurb="Build, split and rewrite file paths as objects, using pure paths that never touch the disk.",
    slides=(
        Slide(
            title="Join paths with /",
            text="A pure path is just a name for a location; nothing needs to exist. The / operator joins pieces with the right separator.",
            code=r"""from pathlib import PurePosixPath
home = PurePosixPath("/home")
p = home / "ana" / "notes.txt"
print(p)
print(type(p).__name__)""",
            output="/home/ana/notes.txt\nPurePosixPath",
            point="path / 'name' joins; no slashes to count by hand.",
        ),
        Slide(
            title="name, stem and suffix",
            text="name is the last piece. stem is the name without its final extension, and suffix is that extension with its dot.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("/data/report.final.csv")
print(p.name)
print(p.stem)
print(p.suffix)""",
            output="report.final.csv\nreport.final\n.csv",
            point="stem drops only the last suffix.",
        ),
        Slide(
            title="suffixes and files with none",
            text="suffixes lists every extension in order, handy for archives like .tar.gz. A name with no dot has an empty suffix, not None.",
            code=r"""from pathlib import PurePosixPath
a = PurePosixPath("backup/archive.tar.gz")
print(a.suffixes)
print(a.suffix)
print(repr(PurePosixPath("Makefile").suffix))""",
            output="['.tar', '.gz']\n.gz\n''",
            point="suffix is the last one; suffixes is all of them.",
        ),
        Slide(
            title="parent and parents",
            text="parent is the folder holding the path. parents is a sequence of every ancestor, nearest first, ending at the root.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("/a/b/c.txt")
print(p.parent)
print(p.parents[1])
print(p.parents[2])
print(len(p.parents))""",
            output="/a/b\n/a\n/\n3",
            point="parents[0] is the same as parent; keep indexing to climb higher.",
        ),
        Slide(
            title="with_suffix, with_name, with_stem",
            text="Paths are immutable, so these return a changed copy. with_stem (3.9+) swaps just the name before the extension.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("/tmp/photo.png")
print(p.with_suffix(".jpg"))
print(p.with_name("cover.png"))
print(p.with_stem("thumb"))""",
            output="/tmp/photo.jpg\n/tmp/cover.png\n/tmp/thumb.png",
            point="Each with_ method returns a new path and leaves the original alone.",
        ),
        Slide(
            title="parts: a path as a tuple",
            text="parts splits a path into its pieces; an absolute path starts with its root. A Windows path starts with its drive.",
            code=r"""from pathlib import PurePosixPath, PureWindowsPath
print(PurePosixPath("/usr/local/bin").parts)
w = PureWindowsPath("C:/Users/Ana/x.txt")
print(len(w.parts))
print(w.parts[0])
print(w.drive)""",
            output="('/', 'usr', 'local', 'bin')\n4\nC:\\\nC:",
            point="parts gives you the pieces without any string splitting.",
        ),
        Slide(
            title="is_absolute",
            text="A POSIX path is absolute when it starts with a slash. A Windows path needs a drive as well as a root, so a bare leading slash is not absolute there.",
            code=r"""from pathlib import PurePosixPath, PureWindowsPath
print(PurePosixPath("/a").is_absolute())
print(PurePosixPath("a/b").is_absolute())
print(PureWindowsPath("C:/x").is_absolute())
print(PureWindowsPath("/x").is_absolute())""",
            output="True\nFalse\nTrue\nFalse",
            point="Absolute means it names one place no matter where you stand.",
        ),
        Slide(
            title="relative_to",
            text="relative_to removes a leading folder from a path. If the path is not under that folder it raises ValueError.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("/srv/app/logs/a.log")
print(p.relative_to("/srv/app"))
try:
    p.relative_to("/etc")
except ValueError as e:
    print(type(e).__name__)""",
            output="logs/a.log\nValueError",
            point="relative_to is how you shorten a path against a base folder.",
        ),
        Slide(
            title="match and full_match patterns",
            text="match compares a pattern from the right end, so a relative pattern can match just the tail. full_match (new in 3.13) must match the whole path, and ** spans folders.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("a/b/c.py")
print(p.match("*.py"), p.match("b/*.py"))
print(p.full_match("*.py"))
print(p.full_match("**/*.py"))""",
            output="True True\nFalse\nTrue",
            point="match looks at the tail; full_match (3.13+) looks at everything.",
        ),
        Slide(
            title="joinpath and absolute pieces",
            text="joinpath does the same as /, with several pieces at once. If a piece is absolute it replaces everything before it, which surprises people.",
            code=r"""from pathlib import PurePosixPath
base = PurePosixPath("/srv")
print(base.joinpath("app", "x.txt"))
print(base / "/etc" / "hosts")""",
            output="/srv/app/x.txt\n/etc/hosts",
            point="Never join a user-supplied absolute piece without checking it.",
        ),
        Slide(
            title="as_posix on a Windows path",
            text="A Windows path prints with backslashes. as_posix gives the same path with forward slashes, which is useful for web addresses and logs.",
            code=r"""from pathlib import PureWindowsPath
p = PureWindowsPath("C:/Users/Ana/x.txt")
print(p)
print(p.as_posix())""",
            output="C:\\Users\\Ana\\x.txt\nC:/Users/Ana/x.txt",
            point="as_posix makes the path look the same on every system.",
        ),
        Slide(
            title="Why pathlib beats string joins",
            text="Joining strings by hand breaks when a piece already ends or starts with a slash. A path object cleans that up, and also knows about names and extensions.",
            code=r"""from pathlib import PurePosixPath
base = "/data/"
print(base + "/x.txt")
print(PurePosixPath(base) / "x.txt")
print(PurePosixPath(base, "x.txt").suffix)""",
            output="/data//x.txt\n/data/x.txt\n.txt",
            point="Paths are objects with methods; strings are just characters.",
        ),
        Slide(
            title="Path versus PurePath",
            text="PurePath and its Posix and Windows kinds only compute with names. Path adds methods that touch the disk, such as exists, read_text and iterdir. Use the pure ones when you only need to reason about names.",
            code=r"""from pathlib import PurePosixPath
p = PurePosixPath("a")
print(hasattr(p, "exists"))
print(hasattr(p, "name"))""",
            output="False\nTrue",
            point="A pure path cannot check the disk, so it is safe to use anywhere.",
        ),
        Slide(
            title="Reading and writing (described)",
            text="A real Path has read_text() and write_text() for whole small files, and open() for the rest. write_text replaces what was there, and mkdir(parents=True, exist_ok=True) makes missing folders. This slide shows no code because it would touch the disk.",
            point="Path.read_text() and Path.write_text() replace most open() calls for small files.",
        ),
        Slide(
            title="Glob patterns (described)",
            text="A real folder path has glob('*.py') for files directly inside it and rglob('*.py') for every level below. The patterns use * for any name and ** for any depth. Results come in no promised order, so wrap them in sorted().",
            point="Use sorted(folder.rglob('*.txt')) for a repeatable list of files.",
        ),
    ),
)
