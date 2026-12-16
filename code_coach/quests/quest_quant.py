"""Quant foundations: exact numbers, probability and statistics, and the fast algorithms market data needs."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 102

QUEST = Quest(
    id="quant",
    title="Quant foundations",
    goal="Handle money and probabilities without rounding surprises, and answer the probability and data "
         "structure questions a quant interview asks.",
    blurb="Floats, Decimal and Fraction first (numbers you can trust), then probability, combinations and "
          "statistics, then the algorithms that keep up with a stream of prices - prefix sums, sliding windows, "
          "heaps - in Python and C++, with the market-microstructure questions.",
    after="Next: Machine learning foundations, and the Problems tab (time yourself).",
    chapters=(
        chapter(
            "Numbers you can trust",
            "Why 0.1 + 0.2 is not 0.3, banker's rounding, Decimal for money and Fraction for exact ratios.",
            wb("python", "float-trap", "decimal-money", "decimal-quantize", "fraction-use", "round-bankers",
               "math-basics", "math-prod", "divmod-base"),
            brain("python", "number"),
            of("predict", "predict-float-sum", "predict-rounding", "predict-pyx-num-decimal",
               "predict-pyx-num-round-digits"),
            concepts("python", "floating-point"),
        ),
        chapter(
            "Probability and statistics",
            "Seeded randomness, counting outcomes, averages and spread - and the expectation questions.",
            wb("python", "random-seed", "statistics-use", "combinations-use", "product-use", "accumulate-use",
               "py-data-stats", "py-data-money"),
            of("puzzles", "pz-warming-up", "pz-temperatures", "pz-stock-room"),
            concepts("python", "probability"),
        ),
        chapter(
            "Fast code for market data",
            "Running totals, sliding windows, heaps and binary search; the same in C++; how an exchange works.",
            wb("python", "algo-prefix-sum", "algo-window-fixed", "algo-window-max", "algo-running-best",
               "algo-two-heaps", "heapq-use", "bisect-use", "algo-binary-search", "deque-use"),
            wb("cpp", "cpp-vector", "cpp-map", "cpp-sort", "cpp-algorithms"),
            concepts("python", "microstructure", "data-structures-big-o"),
        ),
    ),
)
