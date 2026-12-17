"""The oracle for every React answer: the app's own runner (code_coach/react/runner.py).

Shared by the React tab's questions, the React slides, Workbook pages and drills. See the runner for how a case is
bundled and mounted, the probe helpers and the logs-else-HTML rule a React program prints by.
"""

from __future__ import annotations

from code_coach.react.runner import PROGRAM_PROBE, is_react, missing, run, run_program

__all__ = ["PROGRAM_PROBE", "is_react", "missing", "run", "run_program"]
