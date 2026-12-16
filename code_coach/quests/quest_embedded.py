"""Electric vehicles and embedded systems: the C, C++ and Python that embedded and vehicle-software teams hire for.

Built from what such teams publicly ask for (C on small machines, C++ for real-time code, Python for test rigs
and data). Named for the field, not for any company.
"""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 108

QUEST = Quest(
    id="embedded",
    title="Electric vehicles and embedded systems",
    goal="Read and write the C that runs on a small chip, the C++ around it, and the Python that tests it.",
    blurb="Fixed-size integers, bit masks, enums and switch in C - the code that talks to hardware - then C++ "
          "with no surprises (containers, smart pointers, threads), then Python for logging, test scripts and "
          "the data a test rig produces.",
    after="Next: Systems and hardware, Memory in C, and Aerospace and flight software.",
    chapters=(
        chapter(
            "C for small machines",
            "Integer sizes and wraparound, bits and registers, enums, switch, and the bugs that hide in them.",
            brain("c", "c_int", "c_bits", "ct_convert", "ct_storage", "ct_enum", "ct_switch"),
            of("predict", "predict-c-unsigned-char-wrap", "predict-c-bitwise", "predict-c-switch-fallthrough",
               "predict-c-int-division"),
            of("bughunt", "hunt-c-switch-fallthrough", "hunt-c-assign-in-if", "hunt-c-negative-modulo"),
        ),
        chapter(
            "C++ for real-time code",
            "Containers and algorithms, RAII and smart pointers, and code that shares a CPU with other code.",
            wb("cpp", "cpp-vector", "cpp-algorithms", "cpp-sort", "cpp-iterators"),
            of("magnets", "magnet-cpp-unique-ptr", "magnet-cpp-class-constructor"),
            concepts("cpp", "cpp-memory", "concurrency", "cpu-memory"),
        ),
        chapter(
            "Python for test rigs and data",
            "Logs, CSV, packed bytes, quick statistics and tests - the tools around the hardware.",
            wb("python", "py-script-csv", "py-script-log", "logging-use", "test-function", "assert-use", "struct-use",
               "py-data-stats"),
            concepts("python", "os-internals", "build-linking"),
        ),
    ),
)
