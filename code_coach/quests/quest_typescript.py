"""TypeScript from zero: JavaScript's first programs with types on, then the type system itself."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 48

QUEST = Quest(
    id="typescript",
    title="TypeScript from zero",
    goal="Write typed code the compiler is happy with, and read the type errors it gives you.",
    blurb="The first programs with type annotations, then lists, functions and strings, then the TypeScript part: "
          "interfaces, unions and narrowing, generics, and the advanced types real codebases lean on.",
    after="Next: Front-end web, and TypeScript's history in Concepts.",
    chapters=(
        chapter(
            "Beginner: the first programs, typed",
            "Printing, numbers, loops and if - with a type on every name.",
            wb("typescript", "1-25"),
            brain("typescript", "ts_eval", "ts_arrays"),
            of("predict", "predict-ts-tuple", "predict-ts-sort-numbers"),
            of("forms", "ts-sum-evens", "ts-initials", "ts-clamp"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "The everyday tools, and the first errors the compiler catches for you.",
            wb("typescript", "26-56"),
            brain("typescript", "ts_null", "ts_narrow"),
            of("forms", "ts-count-words", "ts-unique-sorted", "ts-longest-word", "ts-title-case"),
            of("errors", "err-ts-wrong-type", "err-ts-property-typo", "err-ts-const", "err-ts-wrong-argument",
               "err-ts-arity"),
        ),
        chapter(
            "Types: the TypeScript part",
            "Interfaces, unions and narrowing, generics, literal types and utility types.",
            wb("typescript", "81-110"),
            brain("typescript", "ts_compile", "ts_generics", "ts_classes", "ts_enum"),
            of("magnets", "magnet-ts-typed-function", "magnet-ts-interface", "magnet-ts-union-narrowing",
               "magnet-ts-generic", "magnet-ts-discriminated-union"),
            of("errors", "err-ts-possibly-undefined", "err-ts-implicit-any", "err-ts-excess-property",
               "err-ts-missing-property", "err-ts-no-overlap"),
            of("predict", "predict-ts-structural", "predict-ts-narrowing", "predict-ts-as-converts-nothing",
               "predict-ts-or-vs-nullish", "predict-ts-enum-numbers"),
        ),
        chapter(
            "Advanced types and real bugs",
            "Mapped and conditional types, branded types, readonly data - and the bugs types do not catch.",
            wb("typescript", "111-152"),
            of("bughunt", "hunt-ts-or-zero-discount", "hunt-ts-sort-default", "hunt-ts-as-strings",
               "hunt-ts-enum-falsy", "hunt-ts-slice-end", "hunt-ts-number-blank", "hunt-ts-string-keys",
               "hunt-ts-includes-objects", "hunt-ts-money-floor", "hunt-ts-foreach-return", "hunt-ts-map-parseint",
               "hunt-ts-shared-default", "hunt-ts-key-order"),
            of("magnets", "magnet-ts2-interface-area", "magnet-ts2-tuple-destructure", "magnet-ts2-enum-switch",
               "magnet-ts2-type-guard", "magnet-ts2-generic-stack", "magnet-ts2-abstract-class"),
            concepts("typescript", "typescript-semantics", "history-typescript"),
        ),
    ),
)
