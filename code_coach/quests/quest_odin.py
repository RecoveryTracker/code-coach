"""Odin from zero: the Odin Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 72

QUEST = Quest(
    id="odin",
    title="Odin from zero",
    goal="Write small Odin programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Odin: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Odin, and Memory in C.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Odin.",
            wb("odin", "1-25"),
            of("forms", "odin-factorial", "odin-fibonacci", "odin-sum-digits", "odin-power-of"),
            concepts("odin", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("odin", "26-48"),
            of("forms", "odin-flatten-deep", "odin-binary-search", "odin-merge-sort"),
            concepts("odin", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("odin", "57-80"),
            of("forms", "odin-hash-string", "odin-bst-depth", "odin-knight-moves"),
            concepts("odin", "latest-versions"),
        ),
    ),
)
