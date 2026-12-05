"""Binary Search in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 130

DECK = Deck(
    id="py-binary-search",
    title="Binary Search in Depth",
    language="python",
    blurb="Invariants, bounds, rotated arrays, peaks, and searching on the answer - plus the off-by-one traps.",
    slides=(
        Slide(
            title="The invariant: where the target can be",
            text="Binary search keeps one promise: if the target exists, it is inside nums[lo..hi]. Each step checks the middle and throws away the half that cannot hold it.",
            code=r"""nums, target = [1, 3, 5, 7, 9, 11], 7
lo, hi = 0, len(nums) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] == target: print("found at", mid); break
    if nums[mid] < target: lo = mid + 1
    else: hi = mid - 1
else: print("missing")""",
            output="found at 3",
            point="Write down the invariant first; the code follows from it.",
        ),
        Slide(
            title="lo <= hi versus lo < hi",
            text="Two common shapes. With lo <= hi the range is inclusive and you return from inside. With lo < hi and hi = len(a), the loop closes in on the first position that works and you return lo.",
            code=r"""nums = [1, 3, 5, 7]
def first_ge(x):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
print(first_ge(5), first_ge(6), first_ge(8))""",
            output="2 3 4",
            point="lo < hi with hi = len returns an insertion point.",
        ),
        Slide(
            title="First and last position",
            text="To find where a value starts, find the first index not less than it. To find where it ends, find the first index greater than it and step back one.",
            code=r"""def bound(a, x, right):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x or (right and a[mid] == x): lo = mid + 1
        else: hi = mid
    return lo
a = [5, 7, 7, 8, 8, 10]
print(bound(a, 8, False), bound(a, 8, True) - 1)""",
            output="3 4",
            point="Last position = (first index past it) - 1.",
        ),
        Slide(
            title="bisect does the bounds for you",
            text="bisect_left is the lower bound and bisect_right is the upper bound. Subtracting them counts how many times a value appears, in O(log n).",
            code=r"""from bisect import bisect_left, bisect_right
a = [1, 2, 2, 2, 3]
print(bisect_left(a, 2), bisect_right(a, 2))
print(bisect_right(a, 2) - bisect_left(a, 2))
print(bisect_left(a, 0), bisect_left(a, 9))""",
            output="1 4\n3\n0 5",
            point="Right minus left is the count of equal items.",
        ),
        Slide(
            title="Search in a rotated array",
            text="In a rotated sorted array, one half around mid is always sorted. Check whether the target lies in that sorted half; if so keep it, otherwise keep the other half.",
            code=r"""nums, target, lo, hi = [4, 5, 6, 7, 0, 1, 2], 0, 0, 6
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] == target: break
    if nums[lo] <= nums[mid]:
        if nums[lo] <= target < nums[mid]: hi = mid - 1
        else: lo = mid + 1
    elif nums[mid] < target <= nums[hi]: lo = mid + 1
    else: hi = mid - 1
print(mid)""",
            output="4",
            point="Find the sorted half, then ask if the target is in it.",
        ),
        Slide(
            title="Minimum of a rotated array",
            text="Compare mid with the right end. If mid is bigger, the break (and the minimum) lies to its right. Otherwise the minimum is at mid or to its left.",
            code=r"""nums = [3, 4, 5, 1, 2]
lo, hi = 0, len(nums) - 1
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] > nums[hi]: lo = mid + 1
    else: hi = mid
print(nums[lo])""",
            output="1",
            point="mid > right end means the minimum is on the right.",
        ),
        Slide(
            title="Finding a peak",
            text="Binary search does not need sorted data, only a rule that points toward an answer. If the next item is bigger, a peak lies to the right; otherwise mid itself or something left of it is a peak.",
            code=r"""nums = [1, 2, 1, 3, 5, 6, 4]
lo, hi = 0, len(nums) - 1
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] < nums[mid + 1]: lo = mid + 1
    else: hi = mid
print(lo, nums[lo])""",
            output="5 6",
            point="Climb toward the bigger neighbour.",
        ),
        Slide(
            title="Square root by binary search",
            text="Search the answer itself. We want the biggest mid with mid * mid <= n. Because lo = mid keeps mid, round the middle up with +1 so the loop cannot get stuck.",
            code=r"""def isqrt(n):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid * mid <= n: lo = mid
        else: hi = mid - 1
    return lo
print(isqrt(16), isqrt(17), isqrt(1), isqrt(0))""",
            output="4 4 1 0",
            point="Looking for the last good value? Round mid up.",
        ),
        Slide(
            title="Search on the answer: ship in 3 days",
            text="Find the smallest ship capacity that moves all packages in order within 3 days. A bigger capacity never hurts, so test a capacity with a greedy count and binary search the capacity.",
            code=r"""w = [3, 2, 2, 4, 1, 4]; lo, hi = max(w), sum(w)
def days(cap, load=0, n=1):
    for x in w:
        if load + x > cap: n, load = n + 1, 0
        load += x
    return n
while lo < hi:
    mid = (lo + hi) // 2
    lo, hi = (lo, mid) if days(mid) <= 3 else (mid + 1, hi)
print(lo)""",
            output="6",
            point="If 'is X enough?' flips once from no to yes, search X.",
        ),
        Slide(
            title="Koko eating bananas",
            text="Koko has 8 hours to eat piles of bananas, one pile at a time. Find the slowest speed that still works: a speed s needs the sum of ceil(pile / s) hours.",
            code=r"""from math import ceil
piles = [3, 6, 7, 11]
lo, hi = 1, max(piles)
while lo < hi:
    mid = (lo + hi) // 2
    if sum(ceil(p / mid) for p in piles) <= 8: hi = mid
    else: lo = mid + 1
print(lo)""",
            output="4",
            point="Check a speed in O(n), search speeds in O(log max).",
        ),
        Slide(
            title="Searching a 2D matrix",
            text="If each row continues from the previous row's end, the grid is one long sorted list. Treat index mid as row mid // cols and column mid % cols.",
            code=r"""m, target = [[1, 3, 5], [7, 9, 11], [13, 15, 17]], 13
lo, hi = 0, 8
while lo <= hi:
    mid = (lo + hi) // 2
    v = m[mid // 3][mid % 3]
    if v == target: print(mid // 3, mid % 3); break
    lo, hi = (mid + 1, hi) if v < target else (lo, mid - 1)""",
            output="2 0",
            point="Flat index to grid: divide for the row, mod for the column.",
        ),
        Slide(
            title="Off-by-one: pick a pair and stick",
            text="hi = len(a) goes with lo < hi. hi = len(a) - 1 goes with lo <= hi. Mix them and a target past the end gets the wrong answer.",
            code=r"""a = [2, 4, 6]
def search(x, hi):
    lo = 0
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
print(search(9, len(a)), search(9, len(a) - 1))""",
            output="3 2",
            point="Match the starting hi to the loop condition.",
        ),
        Slide(
            title="Avoiding the infinite loop",
            text="If a branch sets lo = mid, and mid rounds down, lo can stay put forever. Round mid up for that branch, as the +1 does below.",
            code=r"""for rounding in (0, 1):
    lo, hi, steps = 0, 1, 0
    while lo < hi and steps < 5:
        lo = (lo + hi + rounding) // 2
        steps += 1
    print(rounding, lo, steps)""",
            output="0 0 5\n1 1 1",
            point="lo = mid needs mid rounded up; hi = mid needs rounded down.",
        ),
        Slide(
            title="A reusable first-True search",
            text="Many problems are the same shape: a yes/no test that is False for small values and True from some point on. Search for the first True and you can reuse one template.",
            code=r"""def first_true(lo, hi, ok):
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid): hi = mid
        else: lo = mid + 1
    return lo
print(first_true(0, 100, lambda x: x * x >= 50))""",
            output="8",
            point="Monotonic yes/no test: binary search finds the flip.",
        ),
        Slide(
            title="Why it is O(log n): count the steps",
            text="Each step halves the range, so you can only halve n about log2(n) times. Going always right is the worst case; a million items need just 20 steps.",
            code=r"""for n in (8, 1000, 10**6):
    lo, hi, steps = 0, n - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        lo = mid + 1
    print(n, steps)""",
            output="8 4\n1000 10\n1000000 20",
            point="Doubling the data adds just one more step.",
        ),
    ),
)
