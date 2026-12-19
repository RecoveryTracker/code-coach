"""How to start the esbuild in web/node_modules, on every platform.

npm leaves `node_modules/esbuild/bin/esbuild` as a small JavaScript launcher on Windows, so the web tests ran it as
`node <that file>`. On Linux and macOS esbuild's install step swaps that file for the native program itself, and node
cannot read a binary as JavaScript ("SyntaxError: Invalid or unexpected token"). `esbuild_argv` looks at the file and
gives the right start of a command line for either.
"""

from __future__ import annotations

from pathlib import Path


def is_native(path: Path) -> bool:
    """True when the file is a compiled program (ELF on Linux, Mach-O on macOS, PE on Windows), not a script."""
    try:
        with open(path, "rb") as f:
            head = f.read(4)
    except OSError:
        return False
    return head in (b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe") or head[:2] == b"MZ"


def esbuild_argv(node: str | None, path: Path) -> list[str]:
    """The command that runs esbuild: the program itself when it is native, else node with the launcher."""
    return [str(path)] if is_native(path) else [str(node), str(path)]
