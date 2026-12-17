"""React core: four JavaScript activities about what a React component does.

What Shows (the text a JSX expression puts on the page), Log Order (renders and
effects, in order), Render Again? (which state updates cause a render) and Will
It Render? (what React refuses to draw). They are JavaScript activities - React is
JavaScript - played under the app's JavaScript language, with ids starting
`rx_` and `oracle="react"`: the plain node oracle cannot run them, so
tests/test_brain_packs.py holds every template to React 19 in a real browser
(`ReactOracleTests`, through code_coach/react/runner.py), and "Run it" sends the
program to the runner's React driver (`isReactActivity` in brainRound.ts).

The templates and their hand-worked answers are in `_react_brain.py`. PROBES says
how each activity reads its answer off the mounted page; the oracle test and
nothing else uses it.
"""

from __future__ import annotations

from . import _react_brain as rb
from ._model import Pool
from .items import Activity

#: How each activity's answer is read off the page (a probe for the React runner: code_coach/react/runner.py). Will It
#: Render?'s probe answers "fine"; a program that throws or does not compile is "error" (the runner's "ERROR: ...").
PROBES = {
    "rx_show": "return text();",
    "rx_logs": 'return logs.join(" ");',
    "rx_again": 'return logs.filter((l) => l === "R").length > 1 ? "yes" : "no";',
    "rx_error": 'return "fine";',
}

ACTIVITIES: tuple[Activity, ...] = (
    Activity("rx_show", "What Shows", "A React component: what text ends up on the page? The brackets are part of it.",
             "What text is on the page?", 10, "type", 4.0, 15.0, Pool(rb.SHOWS),
             group="Quick reads", concepts=("falsy", "short-circuit", "ternary", "array"), oracle="react"),
    Activity("rx_logs", "Log Order", "Renders and effects: what does it log, in order? Type the words with spaces.",
             "What does it log, in order?", 8, "type", 8.0, 30.0, Pool(rb.LOGS),
             group="Predict the result", concepts=("state", "closure", "callback"), oracle="react"),
    Activity("rx_again", "Render Again?", "After the effect sets state, does App render a second time? Left for no, "
             "right for yes.", "Does App render again?", 10, "pick", 4.0, 16.0, Pool(rb.AGAIN), ("no", "yes"),
             group="Spot the problem", concepts=("identity", "mutation", "reference", "state", "equality"),
             oracle="react"),
    Activity("rx_error", "Will It Render?", "Does this component render, or does React stop with an error? Left for "
             "fine, right for error.", "Does it render?", 10, "pick", 4.0, 16.0, Pool(rb.ERRORS), ("fine", "error"),
             group="Spot the problem", concepts=("exception", "error", "object", "undefined"), oracle="react"),
)
