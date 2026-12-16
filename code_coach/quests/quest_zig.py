"""Zig from zero: the Zig Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 70

QUEST = Quest(
    id="zig",
    title="Zig from zero",
    goal="Write small Zig programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Zig: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Zig, and Memory in C.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Zig.",
            wb("zig", "1-25"),
            concepts("zig", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("zig", "26-48"),
            concepts("zig", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("zig", "57-80"),
            concepts("zig", "latest-versions"),
        ),
    ),
)
