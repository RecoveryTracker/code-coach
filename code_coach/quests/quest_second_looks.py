"""Second looks: the small traps left over - Python surprises, TypeScript and React refusals, and three bug hunts."""

from code_coach.quests import Quest, chapter, of, wb

ORDER = 140

QUEST = Quest(
    id="second-looks",
    title="Second looks",
    goal="Catch the small surprises that survive a first reading: a stray comma, a void, a prop in the wrong case.",
    blurb="Python pages and puzzles on what looks the same but is not, then the errors TypeScript and React raise "
          "on purpose, then a few bugs that only show in the output.",
    after="Next: Gotchas - an endless feed of these, one card at a time.",
    chapters=(
        chapter(
            "Python, looked at twice",
            "Cleanup that always happens, sorting by two things, set maths, then the comma that makes a tuple, "
            "slices past the end, printing inside a list, and how division and sorting really behave.",
            wb("python", "116", "120", "132"),
            of("predict", "predict-one-tuple", "predict-slice-past-end", "predict-print-repr",
               "predict-pyx-iter-zip-enumerate"),
            of("trace", "trace-py-floor-division", "trace-py-negative-floor", "trace-py-set-size",
               "trace-py-dict-running", "trace-py-sorted-vs-sort"),
            of("errors", "err-py-average-of-nothing"),
        ),
        chapter(
            "JavaScript, looked at twice",
            "A tenth plus two tenths, what push hands back, and a class that points at another of itself.",
            of("predict", "js-float"),
            of("trace", "trace-js-push-returns-length"),
            wb("javascript", "166", "167"),
        ),
        chapter(
            "TypeScript says no",
            "What find may hand back, readonly, a const used too early, a missing return, a field never set, void.",
            of("errors", "err-ts-find-undefined", "err-ts-readonly", "err-ts-before-declaration",
               "err-ts-missing-return", "err-ts-uninitialized-field"),
            of("predict", "predict-ts-void-return"),
        ),
        chapter(
            "React says no",
            "A callback prop spelled differently, an effect that has not run yet, a component that throws.",
            of("errors", "err-react-prop-case", "err-react-effect-later", "err-react-own-throw"),
            of("bughunt", "hunt-react-string-qty"),
        ),
        chapter(
            "Wrong only in the output",
            "Too many balances, and members charged a negative price.",
            of("bughunt", "hunt-balances-indent", "hunt-js-member-price"),
        ),
    ),
)
