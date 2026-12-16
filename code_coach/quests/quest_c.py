"""C from zero: the C Workbook with the C drills, traps and puzzles - the first steps before Memory in C."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 38

QUEST = Quest(
    id="c",
    title="C from zero",
    goal="Write small C programs that compile cleanly, and know what printf, integer division and a char really do.",
    blurb="The first programs in C: printing with printf, whole-number arithmetic, loops and if. Then arrays, "
          "strings and functions, then a second round of every idea with the C toolbox (string functions, "
          "macros, switch) - each chapter with the quick drills and the traps C is famous for.",
    after="Next: Memory in C (pointers, malloc and free), then the C++ quest.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "printf, arithmetic that throws away the fraction, variables, loops and if.",
            wb("c", "1-25"),
            brain("c", "c_int", "c_printf", "c_loop", "c_order"),
            of("predict", "predict-c-int-division", "predict-c-char-arithmetic", "predict-c-increment"),
            of("magnets", "magnet-c-function-before-main", "magnet-c-sum-array"),
        ),
        chapter(
            "Building up: arrays, strings, functions",
            "Arrays you walk with an index, strings that end in a zero byte, and functions that return a value.",
            wb("c", "26-48"),
            brain("c", "c_array", "c_string", "c_scope", "cs_compare", "cs_find", "ct_switch", "ct_recurse"),
            of("forms", "c-array-sum", "c-string-length", "c-count-char", "c-digit-sum", "c-max-or-zero"),
            of("magnets", "magnet-c-digits", "magnet-c-recursion", "magnet-c-fill-array", "magnet-c-grid",
               "magnet-c-switch-break"),
            of("bughunt", "hunt-c-stray-semicolon", "hunt-c-assign-in-if", "hunt-c-char-range"),
        ),
        chapter(
            "Practice: every idea again, with the C toolbox",
            "The \"more\" pages, then snprintf, parsing, macros and typedef, and the questions interviews ask.",
            wb("c", "57-80"),
            brain("c", "cs_snprintf", "cs_parse", "cs_class", "ct_macro", "ct_typedef"),
            of("predict", "predict-c-short-circuit", "predict-c-macro-brackets", "predict-c-strcmp",
               "predict-c-enum-values", "predict-c-printf-returns"),
            of("forms", "c-binary-search", "c-merge-sorted", "c-is-anagram", "c-bug-count-upper",
               "c-bug-second-highest"),
            concepts("c", "c-semantics", "history-c"),
        ),
    ),
)
