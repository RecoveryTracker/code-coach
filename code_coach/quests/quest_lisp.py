"""Common Lisp from zero: the Common Lisp Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 74

QUEST = Quest(
    id="lisp",
    title="Common Lisp from zero",
    goal="Write small Common Lisp programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Common Lisp: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Common Lisp.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Common Lisp.",
            wb("lisp", "1-25"),
            concepts("lisp", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("lisp", "26-48"),
            concepts("lisp", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("lisp", "57-80"),
            concepts("lisp", "latest-versions"),
        ),
    ),
)
