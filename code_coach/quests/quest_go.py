"""Go from zero: the Go Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 54

QUEST = Quest(
    id="go",
    title="Go from zero",
    goal="Write small Go programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Go: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Go.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Go.",
            wb("go", "1-25"),
            concepts("go", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("go", "26-48"),
            concepts("go", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("go", "57-80"),
            concepts("go", "latest-versions"),
        ),
    ),
)
