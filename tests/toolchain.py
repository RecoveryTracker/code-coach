"""Whether a language can be built and run on this machine, for tests that must SKIP a missing toolchain.

The app hides content whose toolchain is missing (`engine.if_rust`, `if_dart`, ...), so a test that expects that
content must ask first. It asks the app's own probe, so the tests and the app agree on what is installed.
"""

from __future__ import annotations

from code_coach.gotchas import toolchains


def usable(language: str) -> bool:
    """True when this language's toolchain is installed (Python and SQL always are)."""
    return toolchains.available(language)
