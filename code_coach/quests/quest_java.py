"""Java from zero: the Java Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 56

QUEST = Quest(
    id="java",
    title="Java from zero",
    goal="Write small Java programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Java: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Java.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Java.",
            wb("java", "1-25"),
            concepts("java", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("java", "26-48"),
            concepts("java", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("java", "57-80"),
            concepts("java", "history-java"),
            concepts("java", "latest-versions"),
        ),
    ),
)
