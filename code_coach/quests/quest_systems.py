"""Systems and hardware: bits and bytes, memory and the CPU, and what the operating system does for you."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 106

QUEST = Quest(
    id="systems",
    title="Systems and hardware",
    goal="Explain what a computer does with your program: the bits of a number, where memory lives, how the CPU "
         "and the operating system run it.",
    blurb="Bits, masks, sizes and number bases (in C and Python), then pointers, the stack and the heap and the "
          "memory hierarchy, then processes, threads, building and linking, and the network.",
    after="Next: Memory in C, Rust from zero, and Electric vehicles and embedded systems.",
    chapters=(
        chapter(
            "Bits and bytes",
            "Binary and hex, bit operators and masks, how big each integer type is, and raw bytes in Python.",
            brain("c", "c_bits", "c_int", "ct_sizeof", "ct_convert"),
            brain("python", "logic_bits"),
            wb("python", "number-bases", "bytes-use", "struct-use"),
            of("predict", "predict-c-bitwise", "predict-c-unsigned-wrap"),
        ),
        chapter(
            "Memory and the CPU",
            "Addresses and pointers, storage duration, asking for memory - and why caches make some code fast.",
            brain("c", "cp_says", "cp_walk", "ct_storage"),
            wb("c", "c-malloc", "c-sizeof"),
            concepts("c", "c-memory-basics", "cpu-memory", "floating-point"),
        ),
        chapter(
            "The operating system and the network",
            "Processes and threads, what the build and the linker do, and what happens on the wire.",
            brain("c", "ct_macro"),
            wb("python", "threadpool-map", "py-script-env"),
            concepts("c", "os-internals", "concurrency", "build-linking", "networking"),
        ),
    ),
)
