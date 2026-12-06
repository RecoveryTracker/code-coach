"""Python from zero: the Workbook's first pages with the Brain Drills that read the same ideas back."""

from code_coach.quests import Quest, brain, chapter, wb

ORDER = 20

QUEST = Quest(
    id="python",
    title="Python from zero",
    goal="Write small Python programs without looking anything up.",
    blurb="Printing, numbers and loops, then lists, functions and strings, then dictionaries, classes and errors - "
          "each chapter with the quick drills that make reading Python automatic.",
    after="Next: the Workbook's algorithm pages (p.289 on) and the LeetCode tab.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "One new idea per page: print, arithmetic, variables, loops and if.",
            wb("python", "1-25"),
            brain("python", "eval", "truthy", "loop_range", "loop_total", "type", "equal"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "The everyday tools, written dozens of times until they are boring.",
            wb("python", "26-56"),
            brain("python", "loops", "trace", "index", "slice", "col_after", "col_lookup", "str_split", "str_case",
                  "return", "fn_scope"),
        ),
        chapter(
            "Ready for real code: data, classes, errors",
            "Comprehensions, dicts, unpacking, classes and exceptions - the Python most programs are made of.",
            wb("python", "81-110"),
            brain("python", "loop_comp", "col_unpack", "col_sort", "cls_attr", "cls_method", "cls_inherit",
                  "err_which", "err_flow", "mutate", "fn_defaults"),
        ),
    ),
)
