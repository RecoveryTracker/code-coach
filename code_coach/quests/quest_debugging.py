"""Debugging by eye: read the message, find the line, spot the bug - before running anything."""

from code_coach.quests import Quest, brain, chapter, of

ORDER = 120

QUEST = Quest(
    id="debugging",
    title="Debugging by eye",
    goal="Read an error message, or a wrong answer, and find the line to blame before running the code again.",
    blurb="What Python's and JavaScript's error messages are really saying, then finding the bug from what the "
          "program got wrong, then stopping a program part way and saying what it holds.",
    after="Next: Tickets - a whole codebase, a bug report, and nobody pointing at the line.",
    chapters=(
        chapter(
            "Read Python's messages",
            "The last line names the problem; the line above it says where. Then the common ones, one at a time.",
            brain("python", "err_message", "err_line", "err_crash"),
            of("errors", "err-py-name-typo", "err-py-str-plus-int", "err-py-index-out-of-range",
               "err-py-missing-key", "err-py-tuple-assign", "err-py-unpack-count", "err-py-forgot-return",
               "err-py-int-of-word", "err-py-missing-argument", "err-py-forgot-self", "err-py-list-push",
               "err-py-sort-returns-none", "err-py-none-compare", "err-py-iterate-int"),
        ),
        chapter(
            "Read JavaScript's messages",
            "undefined and null, names used too early, a value that is not the thing you called.",
            brain("javascript", "err_message", "err_line", "err_flow", "err_crash"),
            of("errors", "err-prop-of-undefined", "err-not-defined", "err-const-assign", "err-prop-of-null",
               "err-not-a-function", "err-js-map-on-object", "err-method-of-undefined", "err-before-declared",
               "err-not-iterable", "err-undefined-from-function", "err-out-of-block", "err-js-class-without-new"),
        ),
        chapter(
            "Spot the bug",
            "No message at all: a wrong total, one line off, a typo. Quick drills, then bug reports.",
            brain("python", "err_fix", "err_offby", "err_typo", "error", "syntax", "brackets"),
            brain("javascript", "err_fix", "err_offby", "err_typo", "error", "syntax", "brackets"),
            of("bughunt", "hunt-free-shipping", "hunt-class-average", "hunt-cart-quantity", "hunt-zero-quantity",
               "hunt-floor-average", "hunt-oldest-age", "hunt-recent-zero", "hunt-last-page",
               "hunt-round-half-even", "hunt-js-weekend", "hunt-js-high-scores", "hunt-js-april-in-q1",
               "hunt-js-first-tag", "hunt-js-zero-missing", "hunt-js-tip-as-text", "hunt-js-empty-day"),
        ),
        chapter(
            "Stop it part way",
            "Freeze a running program in your head and say what each name holds right now.",
            of("trace", "trace-accumulator", "trace-py-running-total", "trace-py-while-counter",
               "trace-py-range-end", "trace-py-nested-loop", "trace-loop-variable-after", "trace-py-collatz",
               "trace-building-array", "trace-js-while-continue", "trace-js-reduce-midway",
               "trace-py-recursion-depth"),
        ),
    ),
)
