"""Python deep dive: decorators, generators, the data model, typing, memory and the standard library."""

from code_coach.quests import Quest, chapter, concepts, of, wb

ORDER = 128

QUEST = Quest(
    id="python-deep",
    title="Python deep dive",
    goal="Use Python's deeper features on purpose - and answer the interview questions about how they work.",
    blurb="Closures and decorators, iterators and generators, the data model behind every class, type hints, "
          "memory and the outputs that trick people - each with its interview questions - then a tour of the "
          "standard library and the review pages.",
    after="Next: Algorithms for interviews, or the Python Canvas tracks.",
    chapters=(
        chapter(
            "Scope, closures and decorators",
            "nonlocal and global, closures, writing a decorator and keeping its name with wraps, partial.",
            concepts("python", "py-scope-decorators"),
            wb("python", "117-118", "156", "171", "199", "222"),
        ),
        chapter(
            "Iterators and generators",
            "The iterator protocol, yield and yield from, send, and the itertools that take, chain and pair.",
            concepts("python", "py-iterators-generators"),
            wb("python", "114-115", "165", "177", "183", "187", "206", "210-213", "255", "257"),
            of("errors", "err-py-generator-used-up"),
        ),
        chapter(
            "Classes and the data model",
            "Dataclasses, the dunder methods, properties, MRO, abstract bases, slots, descriptors and metaclasses.",
            concepts("python", "py-data-model"),
            wb("python", "124-125", "128", "131", "141-145", "178", "181", "185", "194", "198", "200-202", "205",
               "214-216", "231", "246", "249", "256", "259", "268", "288"),
        ),
        chapter(
            "Types",
            "Hints, Optional, protocols, generics and TypedDict - and the fact that nothing enforces them.",
            concepts("python", "py-typing"),
            wb("python", "121-123", "195", "217", "228", "241"),
            of("predict", "predict-pyx-typing-not-enforced"),
        ),
        chapter(
            "Memory and tricky outputs",
            "Mutable defaults, is against ==, copies, caching, weak references - and the outputs that surprise people.",
            concepts("python", "py-memory-performance", "py-tricky-outputs"),
            wb("python", "111-113", "154-155", "182", "242", "260"),
            of("predict", "predict-string-copy", "predict-append-extend", "predict-sort-returns",
               "predict-bool-is-int", "predict-dict-get", "predict-in-a-dict"),
        ),
        chapter(
            "Everyday standard library",
            "Formatting, sorting, regex, paths and files, dates, match, the walrus and the small tools.",
            wb("python", "129-130", "133-134", "138-140", "148", "150", "152-153", "158-161", "164", "169-170",
               "174-176", "196-197", "207-208", "221", "223-225", "227", "232-233"),
        ),
        chapter(
            "The wider library",
            "textwrap, Counter, dates with time zones, pickle, ChainMap, ExitStack, difflib, graphlib, zipfile...",
            wb("python", "238-240", "244-245", "247-248", "250-253", "258", "262-267", "269-280", "282", "284",
               "286-287"),
        ),
        chapter(
            "Review",
            "Twenty review pages that mix everything above.",
            wb("python", "382-401"),
        ),
    ),
)
