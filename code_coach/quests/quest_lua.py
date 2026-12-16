"""Lua from zero: the Lua Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 68

QUEST = Quest(
    id="lua",
    title="Lua from zero",
    goal="Write small Lua programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Lua: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Lua.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Lua.",
            wb("lua", "1-25"),
            concepts("lua", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("lua", "26-48"),
            concepts("lua", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("lua", "57-80"),
            concepts("lua", "latest-versions"),
        ),
    ),
)
