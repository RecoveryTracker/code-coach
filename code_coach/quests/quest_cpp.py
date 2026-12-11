"""C++ from zero: the C++ Workbook with its own pages (vector, map, sort, iterators), the puzzles and the questions."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 45

QUEST = Quest(
    id="cpp",
    title="C++ from zero",
    goal="Write everyday C++ with the standard library, and say how it manages memory without a garbage collector.",
    blurb="The same first programs as every language, then strings and maps, then the standard library pages "
          "(vector, unordered_map, sort with a lambda, iterators, algorithms), then smart pointers and RAII.",
    after="Next: the LeetCode tab in C++, and C++'s history in Concepts.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, loops and decisions - written in C++.",
            wb("cpp", "1-25"),
            of("predict", "predict-cpp-int-division", "predict-cpp-char-plus-int", "predict-cpp-pre-post-increment"),
            of("magnets", "magnet-cpp-function-before-main", "magnet-cpp-vector-push", "magnet-cpp-string-concat"),
        ),
        chapter(
            "Building up: functions, strings, maps",
            "Pass by value or by reference, std::string's calls, and looking things up.",
            wb("cpp", "26-56"),
            of("predict", "predict-cpp-reference", "predict-cpp-pass-by-value", "predict-cpp-map-brackets",
               "predict-cpp-range-for-copy", "predict-cpp-string-size", "predict-cpp-auto-deduction"),
            of("magnets", "magnet-cpp-reference-param", "magnet-cpp-map-count", "magnet-cpp-overload",
               "magnet-cpp-class-constructor"),
            of("bughunt", "hunt-cpp-find-npos", "hunt-cpp-switch-break", "hunt-cpp-vector-by-value",
               "hunt-cpp-map-brackets"),
            concepts("cpp", "cpp-semantics"),
        ),
        chapter(
            "The standard library and memory",
            "Containers, algorithms and iterators; then RAII and smart pointers instead of new and delete.",
            wb("cpp", "81-91"),
            of("predict", "predict-cpp-sort-vector"),
            of("magnets", "magnet-cpp-sort-lambda", "magnet-cpp-structured-bindings", "magnet-cpp-unique-ptr"),
            of("bughunt", "hunt-cpp-sort-wrong-field", "hunt-cpp-size-minus-one"),
            concepts("cpp", "cpp-memory", "history-cpp"),
        ),
    ),
)
