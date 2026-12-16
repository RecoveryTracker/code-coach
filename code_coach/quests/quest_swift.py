"""Swift from zero: the Swift Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 62

QUEST = Quest(
    id="swift",
    title="Swift from zero",
    goal="Write small Swift programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Swift: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Swift.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Swift.",
            wb("swift", "1-25"),
            concepts("swift", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("swift", "26-48"),
            concepts("swift", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("swift", "57-80"),
            concepts("swift", "latest-versions"),
        ),
    ),
)
