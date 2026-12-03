"""Forms: the classic interview patterns, in their plainest form.

Each kata here is one pattern with nothing else around it - a hash map, two
pointers, a sliding window, a stack, a monotonic stack, prefix sums, binary
search, interval merging, grouping, counting, dynamic programming and
backtracking. The brief says what goes in and what comes out and never names
the technique: knowing which tool the problem is asking for is the skill.

Where a problem could have several right answers (which pair, which order),
the brief pins one down, so the marker can compare exactly and a person can
work the answer out by hand.

Each reference stands alone in its own body (imports included) because Show
answer hands over its source as it is.
"""

from __future__ import annotations

from code_coach.kata import Kata

FAMILY = "Patterns"


def _max_window_sum(nums, k):
    if k < 1 or k > len(nums):
        return 0
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best


def _climb_ways(n):
    before, now = 1, 1
    for _ in range(n - 1):
        before, now = now, before + now
    return now


def _two_sum_indices(nums, target):
    seen = {}
    for j, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], j]
        if n not in seen:
            seen[n] = j
    return []


def _has_pair_with_sum(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return True
        if total < target:
            left += 1
        else:
            right -= 1
    return False


def _search_insert(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def _valid_brackets(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif not stack or stack.pop() != pairs[ch]:
            return False
    return not stack


def _range_sums(nums, queries):
    prefix = [0]
    for n in nums:
        prefix.append(prefix[-1] + n)
    return [prefix[j + 1] - prefix[i] for i, j in queries]


def _longest_unique_run(text):
    last = {}
    start = 0
    best = 0
    for i, ch in enumerate(text):
        if ch in last and last[ch] >= start:
            start = last[ch] + 1
        last[ch] = i
        best = max(best, i - start + 1)
    return best


def _merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def _group_anagrams(words):
    groups = {}
    for word in words:
        groups.setdefault("".join(sorted(word)), []).append(word)
    return sorted(sorted(g) for g in groups.values())


def _top_k_frequent(nums, k):
    counts = {}
    for n in nums:
        counts[n] = counts.get(n, 0) + 1
    ranked = sorted(counts, key=lambda n: (-counts[n], n))
    return ranked[:max(k, 0)]


def _next_greater(nums):
    out = [-1] * len(nums)
    waiting = []
    for i, n in enumerate(nums):
        while waiting and nums[waiting[-1]] < n:
            out[waiting.pop()] = n
        waiting.append(i)
    return out


def _power_set(nums):
    items = sorted(nums)
    out = []
    for mask in range(1 << len(items)):
        out.append([items[i] for i in range(len(items)) if mask >> i & 1])
    return sorted(out)


def _min_coins(coins, amount):
    best = [0] + [-1] * amount
    for total in range(1, amount + 1):
        options = [best[total - c] for c in coins
                   if c <= total and best[total - c] >= 0]
        if options:
            best[total] = min(options) + 1
    return best[amount]


PATTERNS: tuple[Kata, ...] = (
    Kata(
        id="pat-max-window-sum", level=1, name="max_window_sum", family=FAMILY,
        brief=(
            "Return the largest sum of k numbers that sit next to each other "
            "in the list. If k is below 1 or larger than the list, return 0."
        ),
        params=("nums", "k"),
        example="max_window_sum([1, 2, 3, 4], 2) is 7",
        hint=(
            "Do not re-add k numbers for every start. Slide: add the number "
            "that enters the window, subtract the one that leaves."
        ),
        cases=(
            ([1, 2, 3, 4], 2), ([], 3), ([5], 1), ([-1, -2, -3], 2),
            ([2, 1, 5, 1, 3, 2], 3), ([1, 2], 3), ([4, -1, 2], 3),
            ([1, 2, 3], 0), ([-5], 1), ([3, 3, 3, 3], 4),
        ),
        solve=_max_window_sum,
        checks=(
            (([1, 2, 3, 4], 2), 7), (([], 3), 0), (([5], 1), 5),
            (([-1, -2, -3], 2), -3), (([2, 1, 5, 1, 3, 2], 3), 9),
        ),
    ),
    Kata(
        id="pat-climb-ways", level=1, name="climb_ways", family=FAMILY,
        brief=(
            "A staircase has n steps and you climb 1 or 2 at a time. Return "
            "how many different sequences of climbs reach exactly the top. "
            "Zero steps has one way: do nothing."
        ),
        params=("n",),
        example="climb_ways(3) is 3  (1+1+1, 1+2, 2+1)",
        hint=(
            "The last climb was a 1 or a 2, so the ways to reach step n are "
            "the ways to reach n-1 plus the ways to reach n-2."
        ),
        cases=((0,), (1,), (2,), (3,), (4,), (5,), (6,), (7,), (10,), (20,)),
        solve=_climb_ways,
        checks=(
            ((0,), 1), ((1,), 1), ((2,), 2), ((3,), 3), ((5,), 8),
            ((10,), 89),
        ),
    ),
    Kata(
        id="pat-two-sum-indices", level=2, name="two_sum_indices", family=FAMILY,
        brief=(
            "Find two different positions whose numbers add up to target and "
            "return them as [first, second] with first < second. If several "
            "pairs work, take the one whose second position is smallest, and "
            "then the one whose first position is smallest. If no pair "
            "works, return an empty list."
        ),
        params=("nums", "target"),
        example="two_sum_indices([2, 7, 11, 15], 9) is [0, 1]",
        hint=(
            "For each number you only need to know whether target minus it "
            "was seen earlier, and where. A dictionary answers that at once."
        ),
        cases=(
            ([2, 7, 11, 15], 9), ([3, 2, 4], 6), ([3, 3], 6), ([], 5),
            ([5], 5), ([1, 2, 3], 10), ([-1, -2, -3, -4], -6),
            ([0, 4, 0], 0), ([1, 5, 1, 5], 6), ([1, 1, 1], 2),
        ),
        solve=_two_sum_indices,
        checks=(
            (([2, 7, 11, 15], 9), [0, 1]), (([3, 2, 4], 6), [1, 2]),
            (([], 5), []), (([5], 5), []),
            (([-1, -2, -3, -4], -6), [1, 3]), (([1, 1, 1], 2), [0, 1]),
        ),
    ),
    Kata(
        id="pat-has-pair-with-sum", level=2, name="has_pair_with_sum", family=FAMILY,
        brief=(
            "The list is sorted from smallest to largest. Return True if two "
            "numbers at different positions add up to target, otherwise "
            "False. A number cannot be paired with itself."
        ),
        params=("nums", "target"),
        example="has_pair_with_sum([1, 2, 3, 4], 6) is True",
        hint=(
            "Because it is sorted, put one marker at each end: too small a "
            "total means move the left one up, too big means move the right "
            "one down."
        ),
        cases=(
            ([1, 2, 3, 4], 6), ([], 0), ([5], 10), ([1, 3, 5], 2),
            ([-3, -1, 2, 4], 1), ([2, 2], 4), ([1, 2, 3], 7), ([0, 0], 0),
            ([1, 4, 6, 8], 12), ([1, 4, 6, 8], 13),
        ),
        solve=_has_pair_with_sum,
        checks=(
            (([1, 2, 3, 4], 6), True), (([], 0), False), (([5], 10), False),
            (([-3, -1, 2, 4], 1), True), (([2, 2], 4), True),
            (([1, 4, 6, 8], 13), False),
        ),
    ),
    Kata(
        id="pat-search-insert", level=2, name="search_insert", family=FAMILY,
        brief=(
            "The list is sorted from smallest to largest with no repeats. "
            "Return the position of target, or, if it is not there, the "
            "position where it would have to be inserted to keep the list "
            "sorted."
        ),
        params=("nums", "target"),
        example="search_insert([1, 3, 5, 6], 2) is 1",
        hint=(
            "Keep a low and a high edge and look at the middle: throw away "
            "the half that cannot hold the answer, and stop when they meet."
        ),
        cases=(
            ([1, 3, 5, 6], 5), ([1, 3, 5, 6], 2), ([1, 3, 5, 6], 7),
            ([1, 3, 5, 6], 0), ([], 3), ([4], 4), ([4], 5), ([4], -1),
            ([-5, -2, 0, 3], -2), ([10, 20, 30], 25),
        ),
        solve=_search_insert,
        checks=(
            (([1, 3, 5, 6], 5), 2), (([1, 3, 5, 6], 2), 1),
            (([1, 3, 5, 6], 7), 4), (([], 3), 0), (([4], 5), 1),
            (([4], -1), 0), (([-5, -2, 0, 3], -2), 1),
        ),
    ),
    Kata(
        id="pat-valid-brackets", level=2, name="valid_brackets", family=FAMILY,
        brief=(
            "The text holds only the characters ( ) [ ] { }. Return True if "
            "every bracket is closed by the same kind, in the right order, "
            "and none is left open. The empty text is valid."
        ),
        params=("text",),
        example="valid_brackets(\"([]){}\") is True, valid_brackets(\"([)]\") is False",
        hint=(
            "Remember the open brackets in the order they came. A closer is "
            "only right if it matches the most recent one still open."
        ),
        cases=(
            ("()",), ("",), ("(",), ("([]){}",), ("([)]",), ("{[}",),
            ("]",), ("(((",), ("{[()]}",), ("())",),
        ),
        solve=_valid_brackets,
        checks=(
            (("()",), True), (("",), True), (("(",), False),
            (("([]){}",), True), (("([)]",), False), (("]",), False),
            (("())",), False),
        ),
    ),
    Kata(
        id="pat-range-sums", level=2, name="range_sums", family=FAMILY,
        brief=(
            "queries is a list of [i, j] pairs. For each one, return the sum "
            "of nums from position i to position j, both included. Return "
            "the answers in the order the queries came. The lists you were "
            "given must not change."
        ),
        params=("nums", "queries"),
        example="range_sums([1, 2, 3, 4], [[0, 3], [1, 2]]) is [10, 5]",
        hint=(
            "With many queries, adding up each range again is slow. Build a "
            "running total once; any range is then one subtraction."
        ),
        cases=(
            ([1, 2, 3, 4], [[0, 3], [1, 2], [2, 2]]), ([], []),
            ([5], [[0, 0]]), ([-1, 2, -3], [[0, 2], [0, 0], [1, 2]]),
            ([1, 1, 1, 1], []), ([2, 4, 6, 8, 10], [[0, 4], [3, 4], [1, 3]]),
            ([0, 0], [[0, 1]]), ([7, -7, 7], [[0, 1], [1, 2]]),
            ([3, 1, 4, 1, 5], [[2, 4], [0, 0]]), ([10], [[0, 0], [0, 0]]),
        ),
        solve=_range_sums,
        checks=(
            (([1, 2, 3, 4], [[0, 3], [1, 2], [2, 2]]), [10, 5, 3]),
            (([], []), []), (([5], [[0, 0]]), [5]),
            (([-1, 2, -3], [[0, 2], [0, 0], [1, 2]]), [-2, -1, -1]),
            (([2, 4, 6, 8, 10], [[0, 4], [3, 4], [1, 3]]), [30, 18, 18]),
        ),
    ),
    Kata(
        id="pat-longest-unique-run", level=3, name="longest_unique_run", family=FAMILY,
        brief=(
            "Return the length of the longest stretch of characters in the "
            "text, next to each other, in which no character appears twice."
        ),
        params=("text",),
        example="longest_unique_run(\"abcabcbb\") is 3",
        hint=(
            "Grow a window to the right; when the new character is already "
            "inside it, move the left edge past that character's last "
            "position - never backwards."
        ),
        cases=(
            ("abcabcbb",), ("",), ("a",), ("bbbb",), ("pwwkew",),
            ("abba",), ("dvdf",), ("abcdef",), ("tmmzuxt",), (" ",),
        ),
        solve=_longest_unique_run,
        checks=(
            (("abcabcbb",), 3), (("",), 0), (("a",), 1), (("bbbb",), 1),
            (("pwwkew",), 3), (("abba",), 2), (("tmmzuxt",), 5),
        ),
    ),
    Kata(
        id="pat-merge-intervals", level=3, name="merge_intervals", family=FAMILY,
        brief=(
            "Each interval is a [start, end] pair, and the list is in no "
            "particular order. Join every group of overlapping intervals "
            "into one; intervals that only touch ([1, 2] and [2, 3]) count "
            "as overlapping. Return the result ordered by start. The list "
            "you were given must not change."
        ),
        params=("intervals",),
        example="merge_intervals([[1, 3], [2, 6], [8, 10]]) is [[1, 6], [8, 10]]",
        hint=(
            "Sort by start first. Then each interval either starts inside "
            "the last merged one (stretch its end) or after it (a new one)."
        ),
        cases=(
            ([[1, 3], [2, 6], [8, 10], [15, 18]],), ([],), ([[1, 4]],),
            ([[1, 4], [4, 5]],), ([[5, 6], [1, 2]],), ([[1, 10], [2, 3]],),
            ([[-3, -1], [-2, 2]],), ([[2, 3], [4, 5], [6, 7]],),
            ([[1, 4], [0, 4]],), ([[1, 4], [0, 0]],),
        ),
        solve=_merge_intervals,
        checks=(
            (([[1, 3], [2, 6], [8, 10], [15, 18]],), [[1, 6], [8, 10], [15, 18]]),
            (([],), []), (([[1, 4]],), [[1, 4]]),
            (([[1, 4], [4, 5]],), [[1, 5]]),
            (([[5, 6], [1, 2]],), [[1, 2], [5, 6]]),
            (([[1, 4], [0, 0]],), [[0, 0], [1, 4]]),
        ),
    ),
    Kata(
        id="pat-group-anagrams", level=3, name="group_anagrams", family=FAMILY,
        brief=(
            "Put words made of the same letters into one group. Return a "
            "list of groups: the words inside each group in alphabetical "
            "order (repeats kept), and the groups ordered by their first "
            "word. The list you were given must not change."
        ),
        params=("words",),
        example="group_anagrams([\"tea\", \"tan\", \"eat\"]) is [[\"eat\", \"tea\"], [\"tan\"]]",
        hint=(
            "Two words are anagrams exactly when their letters, sorted, are "
            "the same - so the sorted letters make a good dictionary key."
        ),
        cases=(
            (["eat", "tea", "tan", "ate", "nat", "bat"],), ([],), (["a"],),
            (["ab", "ba", "ab"],), (["abc", "def"],), ([""],),
            (["", "a", ""],),
            (["listen", "silent", "enlist", "google", "gogole"],),
            (["b", "a"],), (["rat", "tar", "art", "car"],),
        ),
        solve=_group_anagrams,
        checks=(
            ((["eat", "tea", "tan", "ate", "nat", "bat"],),
             [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]),
            (([],), []), ((["a"],), [["a"]]),
            ((["ab", "ba", "ab"],), [["ab", "ab", "ba"]]),
            (([""],), [[""]]), ((["b", "a"],), [["a"], ["b"]]),
        ),
    ),
    Kata(
        id="pat-top-k-frequent", level=3, name="top_k_frequent", family=FAMILY,
        brief=(
            "Return the k values that appear most often, the most frequent "
            "first. When two values appear equally often, the smaller value "
            "comes first. If there are fewer than k different values, "
            "return them all; k of 0 gives an empty list."
        ),
        params=("nums", "k"),
        example="top_k_frequent([1, 1, 1, 2, 2, 3], 2) is [1, 2]",
        hint=(
            "Count first. Then sort the distinct values by two things at "
            "once: count (biggest first), then the value itself."
        ),
        cases=(
            ([1, 1, 1, 2, 2, 3], 2), ([], 3), ([5], 1), ([4, 4, 3, 3, 2], 2),
            ([1, 2, 3], 2), ([-1, -1, -2], 1), ([1, 2, 3], 5),
            ([7, 7, 7], 0), ([2, 2, 1, 1, 3, 3, 3], 3), ([0, 0, -1, -1], 2),
        ),
        solve=_top_k_frequent,
        checks=(
            (([1, 1, 1, 2, 2, 3], 2), [1, 2]), (([], 3), []),
            (([5], 1), [5]), (([4, 4, 3, 3, 2], 2), [3, 4]),
            (([-1, -1, -2], 1), [-1]), (([1, 2, 3], 5), [1, 2, 3]),
            (([2, 2, 1, 1, 3, 3, 3], 3), [3, 1, 2]),
        ),
    ),
    Kata(
        id="pat-next-greater", level=4, name="next_greater", family=FAMILY,
        brief=(
            "For each number, find the first number to its right that is "
            "strictly bigger, and put that number in its place. Where there "
            "is none, put -1. Return the new list, the same length as the "
            "one you were given, which must not change."
        ),
        params=("nums",),
        example="next_greater([2, 1, 2, 4, 3]) is [4, 2, 4, -1, -1]",
        hint=(
            "Walk left to right and keep the numbers still waiting for a "
            "bigger one. A new number settles every waiting number smaller "
            "than it - and only ones at the end of that pile."
        ),
        cases=(
            ([2, 1, 2, 4, 3],), ([],), ([5],), ([1, 2, 3],), ([3, 2, 1],),
            ([2, 2, 2],), ([-1, -2, 0],), ([4, 5, 2, 10, 8],),
            ([1, 3, 2, 4],), ([0],),
        ),
        solve=_next_greater,
        checks=(
            (([2, 1, 2, 4, 3],), [4, 2, 4, -1, -1]), (([],), []),
            (([5],), [-1]), (([1, 2, 3],), [2, 3, -1]),
            (([3, 2, 1],), [-1, -1, -1]), (([2, 2, 2],), [-1, -1, -1]),
            (([-1, -2, 0],), [0, 0, -1]),
            (([4, 5, 2, 10, 8],), [5, 10, 10, -1, -1]),
        ),
    ),
    Kata(
        id="pat-subsets", level=4, name="power_set", family=FAMILY,
        brief=(
            "The list holds different integers. Return every subset of it, "
            "the empty one and the whole list included. Write each subset in "
            "ascending order, and order the subsets the way a dictionary "
            "orders words: compare element by element, and a subset that "
            "is the start of another comes first. The list you were given "
            "must not change."
        ),
        params=("nums",),
        example="power_set([2, 1]) is [[], [1], [1, 2], [2]]",
        hint=(
            "For each number there are two choices: leave it out or put it "
            "in. Sort the input first and the order of the output follows."
        ),
        cases=(
            ([],), ([1],), ([1, 2],), ([2, 1],), ([1, 2, 3],), ([-1, 0],),
            ([5, 3],), ([3, 1, 2],), ([1, 2, 3, 4],), ([0],),
        ),
        solve=_power_set,
        checks=(
            (([],), [[]]), (([1],), [[], [1]]),
            (([1, 2],), [[], [1], [1, 2], [2]]),
            (([2, 1],), [[], [1], [1, 2], [2]]),
            (([1, 2, 3],),
             [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]),
            (([-1, 0],), [[], [-1], [-1, 0], [0]]),
        ),
    ),
    Kata(
        id="pat-min-coins", level=4, name="min_coins", family=FAMILY,
        brief=(
            "You have unlimited coins of each value in the list. Return the "
            "fewest coins that add up to exactly amount, or -1 if it cannot "
            "be done. An amount of 0 needs 0 coins."
        ),
        params=("coins", "amount"),
        example="min_coins([1, 3, 4], 6) is 2  (3 + 3)",
        hint=(
            "Greedy fails here (4+1+1 uses three). Work up from 0: the best "
            "for a total is one more than the best for the total left after "
            "some coin."
        ),
        cases=(
            ([1, 2, 5], 11), ([2], 3), ([1], 0), ([], 0), ([], 5),
            ([1], 1), ([2, 5, 10, 1], 27), ([3, 7], 5), ([4, 3, 1], 6),
            ([1, 3, 4], 6),
        ),
        solve=_min_coins,
        checks=(
            (([1, 2, 5], 11), 3), (([2], 3), -1), (([1], 0), 0),
            (([], 0), 0), (([], 5), -1), (([1], 1), 1),
            (([2, 5, 10, 1], 27), 4), (([3, 7], 5), -1),
            (([1, 3, 4], 6), 2),
        ),
    ),
)
