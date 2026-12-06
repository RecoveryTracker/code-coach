"""JavaScript from zero: the Workbook's first JavaScript pages with the matching drills and traps."""

from code_coach.quests import Quest, brain, chapter, of, wb

ORDER = 30

QUEST = Quest(
    id="javascript",
    title="JavaScript from zero",
    goal="Read and write the JavaScript real websites are made of.",
    blurb="The basics, then arrays, functions and strings, then the modern language: destructuring, classes, "
          "promises and the traps (==, this, coercion) that catch everyone once.",
    after="Next: the Canvas tracks (build a game a step at a time) and the Web Lab.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, numbers, variables, loops and if - in JavaScript.",
            wb("javascript", "1-25"),
            brain("javascript", "eval", "truthy", "loop_range", "type", "equal"),
            of("predict", "js-typeof", "js-plus-minus"),
        ),
        chapter(
            "Building up: arrays, functions, strings",
            "The everyday tools, and the first surprises.",
            wb("javascript", "26-56"),
            brain("javascript", "loops", "trace", "index", "slice", "col_after", "str_split", "return", "fn_scope"),
            of("predict", "js-sort-strings", "js-let-loop", "js-const-object"),
        ),
        chapter(
            "Ready for real code: modern JavaScript",
            "Template strings, map/filter/reduce, destructuring, classes, closures and promises.",
            wb("javascript", "81-105"),
            brain("javascript", "fn_mfr", "fn_closure", "cls_attr", "cls_inherit", "col_unpack", "err_which"),
            of("predict", "js-this-arrow", "js-promise-chain", "predict-js-closure-counters"),
        ),
    ),
)
