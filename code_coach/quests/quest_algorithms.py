"""Algorithms for interviews: the Python Workbook's algorithm pages, pattern by pattern, then the puzzles."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 118

QUEST = Quest(
    id="algorithms",
    title="Algorithms for interviews",
    goal="Recognise which pattern a coding-interview problem wants, and write it in Python without a hint.",
    blurb="Counting, two pointers, sliding windows, prefix sums, stacks and binary search first, then linked "
          "lists, trees and graphs, then the harder patterns (heaps, intervals, union-find, tries, dynamic "
          "programming) - with Big-O to say how fast each one is.",
    after="Next: the Problems tab - pick problems by pattern and time yourself.",
    chapters=(
        chapter(
            "The core patterns",
            "Tally, seen-sets, complements, two pointers, windows, prefix sums, stacks and binary search.",
            wb("python", "289-300"),
            brain("python", "fn_recur"),
            concepts("python", "data-structures-big-o"),
        ),
        chapter(
            "Lists, trees and graphs",
            "Walking and reversing linked lists, depth- and breadth-first search, topological order.",
            wb("python", "301-316", "329-341"),
        ),
        chapter(
            "The harder patterns",
            "Monotonic stacks, intervals, flood fill, LCS, two heaps, union-find, tries, Dijkstra - then puzzles.",
            wb("python", "317-328"),
            of("puzzles", "pz-night-shift", "pz-sorting-station", "pz-the-lift", "pz-class-vote", "pz-step-counter",
               "pz-password-rules", "pz-garden-grid", "pz-brackets", "pz-seat-map", "pz-traffic-light",
               "pz-car-park", "pz-temperatures", "pz-last-bus", "pz-word-chain", "pz-meeting-rooms",
               "pz-walking-robot", "pz-shopping-list", "pz-receipts", "pz-digit-string", "pz-warming-up",
               "pz-stock-room"),
        ),
    ),
)
