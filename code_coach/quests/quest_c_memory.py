"""Memory in C: from arrays and strings to malloc, free and linked structures - the basics of managing memory."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 40

QUEST = Quest(
    id="c-memory",
    title="Memory in C",
    goal="Explain the stack and the heap, use malloc and free correctly, and spot a leak or a dangling pointer.",
    blurb="C hands you the memory and trusts you with it. Start with arrays and strings (where the bytes are and "
          "how big), then pointers, then asking for memory and giving it back, then structures that point at "
          "each other - with the interview questions on each.",
    after="Next: Memory in C++ (RAII and smart pointers) in Concepts, and the C++ quest.",
    chapters=(
        chapter(
            "Beginner: where the bytes are",
            "Arrays, strings and sizeof - memory you did not have to ask for.",
            wb("c", "21-25", "30-31"),
            brain("c", "c_array", "c_string", "ct_sizeof", "cs_len"),
            of("predict", "predict-c2-sizeof-strlen", "predict-c-string-array", "predict-c-array-decays"),
            concepts("c", "c-memory-basics"),
        ),
        chapter(
            "Pointers: a value that is an address",
            "&, *, walking with a pointer, passing an address so a function can change your variable.",
            wb("c", "34-34"),
            brain("c", "cp_says", "cp_swap", "cp_walk", "cp_pp", "cp_copy", "cp_init", "cp_str", "ct_storage"),
            of("predict", "predict-c-pointer-arithmetic", "predict-c-struct-copy", "predict-c2-struct-copy",
               "predict-c-static-local"),
            of("magnets", "magnet-c-pointer-swap", "magnet-c-walk-string", "magnet-c-struct-pointer"),
            concepts("c", "c-semantics"),
        ),
        chapter(
            "The heap: asking for memory and giving it back",
            "malloc, calloc, realloc and free; out-parameters; a linked list and a tree you must also free.",
            wb("c", "81-89"),
            brain("c", "cs_copy", "cs_fill", "cp_fptr"),
            of("magnets", "magnet-c-malloc", "magnet-c-linked-list", "magnet-c-build-string"),
            of("bughunt", "hunt-c-last-word", "hunt-c-unsigned-gap"),
            concepts("c", "cpu-memory", "managed-memory"),
        ),
    ),
)
