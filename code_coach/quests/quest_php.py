"""PHP from zero: the PHP Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 66

QUEST = Quest(
    id="php",
    title="PHP from zero",
    goal="Write small PHP programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in PHP: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in PHP.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in PHP.",
            wb("php", "1-25"),
            concepts("php", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("php", "26-48"),
            concepts("php", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("php", "57-80"),
            concepts("php", "latest-versions"),
        ),
    ),
)
