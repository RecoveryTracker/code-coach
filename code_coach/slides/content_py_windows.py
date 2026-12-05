"""Two Pointers and Windows in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 129

DECK = Deck(
    id="py-windows",
    title="Two Pointers and Windows in Depth",
    language="python",
    blurb="Opposite-end pointers, fast and slow pointers, fixed and growing windows, and when a window stops working.",
    slides=(
        Slide(
            title="Opposite ends: valid palindrome",
            text="Put one pointer at each end and walk inward. Skip anything that is not a letter or digit, and stop with False at the first mismatch.",
            code=r"""def pal(s):
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum(): i += 1
        elif not s[j].isalnum(): j -= 1
        elif s[i].lower() != s[j].lower(): return False
        else: i, j = i + 1, j - 1
    return True
print(pal("A man, a plan, a canal: Panama"), pal("race a car"))""",
            output="True False",
            point="Two pointers meet in the middle: O(n) with O(1) space.",
        ),
        Slide(
            title="Opposite ends: sorted squares",
            text="The biggest square is at one of the two ends, because big negatives square large too. Compare the ends, take the larger, and fill the answer from the back.",
            code=r"""nums = [-4, -1, 0, 3, 10]
i, j, out = 0, 4, []
while i <= j:
    if abs(nums[i]) > abs(nums[j]): out.append(nums[i] ** 2); i += 1
    else: out.append(nums[j] ** 2); j -= 1
print(out[::-1])""",
            output="[0, 1, 9, 16, 100]",
            point="When extremes are at both ends, work from both ends.",
        ),
        Slide(
            title="Fast and slow: dedupe in place",
            text="The fast pointer reads every item. The slow pointer marks the end of the unique part, and each new value is copied to just after it.",
            code=r"""nums = [1, 1, 2, 2, 2, 3]
slow = 0
for fast in range(1, len(nums)):
    if nums[fast] != nums[slow]:
        slow += 1
        nums[slow] = nums[fast]
print(slow + 1, nums[:slow + 1])""",
            output="3 [1, 2, 3]",
            point="Read with fast, write with slow.",
        ),
        Slide(
            title="Partitioning: the Dutch flag",
            text="Sort 0s, 1s and 2s in one pass with three pointers. Everything before lo is 0, everything after hi is 2, and mid scans the unknown middle.",
            code=r"""nums = [2, 0, 2, 1, 1, 0]
lo, mid, hi = 0, 0, 5
while mid <= hi:
    if nums[mid] == 0:
        nums[lo], nums[mid] = nums[mid], nums[lo]; lo += 1; mid += 1
    elif nums[mid] == 1: mid += 1
    else: nums[mid], nums[hi] = nums[hi], nums[mid]; hi -= 1
print(nums)""",
            output="[0, 0, 1, 1, 2, 2]",
            point="After swapping a 2 to the back, do not advance mid yet.",
        ),
        Slide(
            title="Three sum: sort, then two pointers",
            text="Sort the list, fix one number, then look for the other two with a pair of pointers that squeeze inward. Too small a total moves the left pointer up; too big moves the right one down.",
            code=r"""nums = sorted([-1, 0, 1, 2, -1, -4])
out = set()
for i in range(len(nums) - 2):
    lo, hi = i + 1, len(nums) - 1
    while lo < hi:
        s = nums[i] + nums[lo] + nums[hi]
        if s == 0: out.add((nums[i], nums[lo], nums[hi])); lo += 1
        elif s < 0: lo += 1
        else: hi -= 1
print(sorted(out))""",
            output="[(-1, -1, 2), (-1, 0, 1)]",
            point="Sorting makes the two-pointer squeeze valid: O(n^2) total.",
        ),
        Slide(
            title="Container with most water",
            text="The area is the shorter wall times the distance. Start with the widest container and always move the shorter wall inward, since moving the taller one can never help.",
            code=r"""h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
i, j, best = 0, 8, 0
while i < j:
    best = max(best, min(h[i], h[j]) * (j - i))
    if h[i] < h[j]: i += 1
    else: j -= 1
print(best)""",
            output="49",
            point="Move the shorter wall; the taller one is not the limit.",
        ),
        Slide(
            title="Fixed window: biggest sum of k",
            text="A fixed window slides one step at a time. Instead of re-adding k numbers, add the new one on the right and subtract the one that left.",
            code=r"""nums, k = [2, 1, 5, 1, 3, 2], 3
s = sum(nums[:k])
best = s
for i in range(k, len(nums)):
    s += nums[i] - nums[i - k]
    best = max(best, s)
print(best, best / k)""",
            output="9 3.0",
            point="Slide by adding the new item and dropping the old one.",
        ),
        Slide(
            title="Growing window: shortest sum >= target",
            text="Grow the right edge until the sum is big enough, then shrink from the left while it still is. Record the length each time. This needs positive numbers.",
            code=r"""nums = [2, 3, 1, 2, 4, 3]
lo = s = 0
best = len(nums) + 1
for hi, x in enumerate(nums):
    s += x
    while s >= 7:
        best = min(best, hi - lo + 1)
        s -= nums[lo]; lo += 1
print(best)""",
            output="2",
            point="Expand to satisfy, shrink to optimise.",
        ),
        Slide(
            title="At most k distinct characters",
            text="Keep counts of what is inside the window. When there are more than k different letters, shrink from the left, deleting a letter from the dict when its count reaches zero.",
            code=r"""s, k = "eceba", 2
seen, lo, best = {}, 0, 0
for hi, ch in enumerate(s):
    seen[ch] = seen.get(ch, 0) + 1
    while len(seen) > k:
        seen[s[lo]] -= 1
        if seen[s[lo]] == 0: del seen[s[lo]]
        lo += 1
    best = max(best, hi - lo + 1)
print(best)""",
            output="3",
            point="A dict of counts tells you what the window holds.",
        ),
        Slide(
            title="Counting with a window: anagrams",
            text="To find where an anagram of p hides in s, slide a window of len(p) and keep its Counter. Whenever the window's Counter equals p's, record the start.",
            code=r"""from collections import Counter
s, p = "abab", "ab"
need, win, out = Counter(p), Counter(), []
for i, ch in enumerate(s):
    win[ch] += 1
    if i >= len(p): win[s[i - len(p)]] -= 1
    if win == need: out.append(i - len(p) + 1)
print(out)""",
            output="[0, 1, 2]",
            point="Add on the right, remove on the left, compare counters.",
        ),
        Slide(
            title="Longest run after k replacements",
            text="A window can be turned into one repeated letter if its size minus its most common letter is at most k. Track the best count seen and slide the window instead of shrinking it.",
            code=r"""from collections import Counter
s, k = "AABABBA", 1
cnt = Counter(); lo = top = 0
for hi, ch in enumerate(s):
    cnt[ch] += 1; top = max(top, cnt[ch])
    if hi - lo + 1 - top > k: cnt[s[lo]] -= 1; lo += 1
print(hi - lo + 1)""",
            output="4",
            point="Window size - most common count = replacements needed.",
        ),
        Slide(
            title="Exactly k = at most k - at most k-1",
            text="Exactly-k windows are awkward, but at-most-k windows are easy. Count the subarrays with at most k distinct values, subtract those with at most k-1, and what is left is exactly k.",
            code=r"""def atmost(a, k):
    cnt, lo, res = {}, 0, 0
    for hi, x in enumerate(a):
        cnt[x] = cnt.get(x, 0) + 1
        while len(cnt) > k:
            y = a[lo]; lo += 1; cnt[y] -= 1
            if not cnt[y]: del cnt[y]
        res += hi - lo + 1
    return res
print(atmost([1, 2, 1, 2, 3], 2) - atmost([1, 2, 1, 2, 3], 1))""",
            output="7",
            point="hi - lo + 1 counts every subarray ending at hi.",
        ),
        Slide(
            title="Minimum window substring",
            text="Count what the window still misses. Grow right until nothing is missing, then shrink left as far as possible, remembering the smallest window found.",
            code=r"""from collections import Counter
s, t = "ADOBECODEBANC", "ABC"
need, miss, lo, best = Counter(t), len(t), 0, ""
for hi, ch in enumerate(s):
    miss -= need[ch] > 0; need[ch] -= 1
    while miss == 0:
        if not best or hi - lo + 1 < len(best): best = s[lo:hi + 1]
        need[s[lo]] += 1; miss += need[s[lo]] > 0; lo += 1
print(best)""",
            output="BANC",
            point="Missing = 0 means valid; then shrink to minimise.",
        ),
        Slide(
            title="When windows fail: negative numbers",
            text="The grow-and-shrink window assumes adding a number never lowers the sum. With negatives that is false, so the window can miss the best answer and you need prefix sums or other tools.",
            code=r"""nums, target = [1, -1, 5], 5
best, lo, s = 99, 0, 0
for hi, x in enumerate(nums):
    s += x
    while s >= target:
        best = min(best, hi - lo + 1); s -= nums[lo]; lo += 1
brute = min(j - i + 1 for i in range(3) for j in range(i, 3) if sum(nums[i:j + 1]) >= target)
print(best, brute)""",
            output="3 1",
            point="Windows need monotonic behaviour; negatives break it.",
        ),
        Slide(
            title="Why a window is O(n)",
            text="The right pointer moves n times. The left pointer only ever moves forward, so it moves at most n times too. Two passes of n steps is still O(n), even with a while loop inside the for loop.",
            code=r"""nums = [2, 3, 1, 2, 4, 3]
moves = 0
lo = s = 0
for hi, x in enumerate(nums):
    s += x
    while s >= 7:
        s -= nums[lo]; lo += 1; moves += 1
print(len(nums), moves)""",
            output="6 5",
            point="Each pointer only moves forward, so total work is O(n).",
        ),
    ),
)
