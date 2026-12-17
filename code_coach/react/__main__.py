"""`python -m code_coach.react FILE.jsx`: run one React program the way engine.run_code does, for the Gotchas quiz's
runner (which runs every language as a command). Prints what the program prints; an error goes to stderr, exit 1."""

from __future__ import annotations

import sys
from pathlib import Path

from code_coach.react.runner import run_program


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m code_coach.react FILE.jsx", file=sys.stderr)
        return 2
    out, err, code = run_program(Path(argv[0]).read_text(encoding="utf-8"))
    sys.stdout.write(out)
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
