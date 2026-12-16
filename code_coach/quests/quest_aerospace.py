"""Aerospace and flight software: careful numbers, orbital physics in code, and C++ that must not fail.

Built from what flight-software teams publicly ask for (C++, C, Python, numerical care, real-time systems). Named
for the field, not for any company.
"""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 110

QUEST = Quest(
    id="aerospace",
    title="Aerospace and flight software",
    goal="Write numerical code that does not drift, model a little orbital physics, and explain what makes "
         "flight software trustworthy.",
    blurb="Floats, conversions and units - and the famous failures they caused - then planets, orbits and "
          "motion in code, then C++ for software that cannot crash: containers, smart pointers, threads and "
          "the operating system underneath.",
    after="Next: Electric vehicles and embedded systems, and Systems and hardware.",
    chapters=(
        chapter(
            "Numbers that must not drift",
            "Float formats and conversions in C, exact decimals in Python, and the bugs that lost rockets.",
            brain("c", "ct_convert", "c_int", "c_printf"),
            of("predict", "predict-c-float-format", "predict-c-int-into-double"),
            wb("python", "float-trap", "decimal-quantize", "math-basics"),
            concepts("c", "floating-point", "famous-bugs"),
        ),
        chapter(
            "Orbits and physics in code",
            "Weight on other planets, units, light-time, Kepler's law, orbits and escape speed; vectors and angles.",
            wb("javascript", "218-227", "js-game-velocity", "js-game-angles", "js-game-distance"),
            of("predict", "predict-jspl-angle-wrap", "predict-jspl-round-negative-half"),
        ),
        chapter(
            "Flight software: C++ and the machine",
            "Containers and algorithms with no surprises, owning memory with RAII, threads and the OS.",
            wb("cpp", "cpp-vector", "cpp-map", "cpp-algorithms"),
            of("magnets", "magnet-cpp-unique-ptr"),
            of("bughunt", "hunt-cpp-size-minus-one"),
            concepts("cpp", "cpp-memory", "concurrency", "os-internals"),
        ),
    ),
)
