"""Loops in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 23

DECK = Deck(
    id="py-loops",
    title="Loops in Depth",
    language="python",
    blurb="range with steps, enumerate and zip, for-else, breaking out of nested loops, and the off-by-one traps.",
    slides=(
        Slide(
            title="for over strings and dicts",
            text="A for loop walks over anything you can iterate. A string gives its characters one at a time; a dict gives its keys.",
            code=r"""for ch in "cat":
    print(ch)
for key in {"a": 1, "b": 2}:
    print(key)""",
            output="c\na\nt\na\nb",
            point="for takes the items of any iterable, one at a time.",
        ),
        Slide(
            title="range(start, stop, step)",
            text="range(stop) counts from 0. range(start, stop) begins at start. A third number is the step. The stop value itself is never included.",
            code=r"""print(list(range(2, 10, 3)))
print(list(range(5)))
print(list(range(3, 6)))
print(len(range(0, 10, 2)))""",
            output="[2, 5, 8]\n[0, 1, 2, 3, 4]\n[3, 4, 5]\n5",
            point="range stops BEFORE stop; the step is the optional third number.",
        ),
        Slide(
            title="Counting down with a negative step",
            text="A negative step walks backwards, so start must be bigger than stop. The stop is still left out.",
            code=r"""print(list(range(5, 0, -1)))
print(list(range(10, 0, -4)))
for i in range(3, 0, -1):
    print(i)
print("go")""",
            output="[5, 4, 3, 2, 1]\n[10, 6, 2]\n3\n2\n1\ngo",
            point="To count down to 1, use range(n, 0, -1).",
        ),
        Slide(
            title="enumerate(start=)",
            text="enumerate hands you a counter along with each item. By default it starts at 0; start= lets you begin at 1 for human-friendly numbering.",
            code=r"""for i, c in enumerate("abc", start=1):
    print(i, c)""",
            output="1 a\n2 b\n3 c",
            point="enumerate(items, start=1) gives (counter, item) pairs.",
        ),
        Slide(
            title="zip and zip(strict=True)",
            text="zip walks several iterables side by side and quietly stops at the shortest. Add strict=True and a length mismatch raises a ValueError instead.",
            code=r"""print(list(zip("ab", [1, 2, 3])))
try:
    list(zip("ab", [1, 2, 3], strict=True))
except ValueError as e:
    print(type(e).__name__)""",
            output="[('a', 1), ('b', 2)]\nValueError",
            point="zip drops extras silently unless you ask for strict=True.",
        ),
        Slide(
            title="for-else",
            text="The else of a loop runs only when the loop finished without hitting break. It reads as 'no break happened'. Handy for searches that may find nothing.",
            code=r"""for nums in ([3, 5], [3, 4]):
    for n in nums:
        if n % 2 == 0:
            print("even", n)
            break
    else:
        print("none")""",
            output="none\neven 4",
            point="for-else: the else runs when there was no break.",
        ),
        Slide(
            title="while-else",
            text="while has the same else. It runs when the condition turns false by itself, and is skipped when a break ends the loop.",
            code=r"""n = 3
while n > 0:
    n -= 1
else:
    print("else ran", n)
while True:
    break
else:
    print("skipped")
print("end")""",
            output="else ran 0\nend",
            point="A break skips the else; a loop that simply ends runs it.",
        ),
        Slide(
            title="break vs continue",
            text="break leaves the whole loop at once. continue abandons only the current round and jumps to the next item.",
            code=r"""for n in range(1, 6):
    if n == 2:
        continue
    if n == 4:
        break
    print(n)""",
            output="1\n3",
            point="continue skips one round; break ends the loop.",
        ),
        Slide(
            title="Breaking out of two loops",
            text="break only leaves the innermost loop. To escape both, put the loops in a function and return, or set a flag that the outer loop checks.",
            code=r"""def find(grid, target):
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v == target:
                return r, c
    return None
print(find([[1, 2], [3, 4]], 3))
print(find([[1, 2], [3, 4]], 9))""",
            output="(1, 0)\nNone",
            point="return is the cleanest way out of nested loops.",
        ),
        Slide(
            title="The loop variable survives",
            text="After a loop ends, its variable still exists and holds the last value. But if the loop never ran, the variable was never created at all.",
            code=r"""for i in range(3):
    pass
print(i)
for j in []:
    pass
try:
    print(j)
except NameError as e:
    print(type(e).__name__)""",
            output="2\nNameError",
            point="The loop variable keeps its last value, unless the loop never ran.",
        ),
        Slide(
            title="Changing a list while looping",
            text="Removing items from the list you are looping over makes the loop skip items. Loop over a copy, written list[:], and change the original safely.",
            code=r"""nums = [1, 2, 3, 4]
for n in nums[:]:
    if n % 2 == 0:
        nums.remove(n)
print(nums)
bad = [2, 4, 6]
for n in bad:
    bad.remove(n)
print(bad)""",
            output="[1, 3]\n[4]",
            point="Iterate over a copy when you change the original.",
        ),
        Slide(
            title="while True with a guard",
            text="A while True loop has no natural end, so give it a way out: a break on success, and a limit so it cannot run forever.",
            code=r"""n, steps = 27, 0
while True:
    if n == 1 or steps >= 5:
        break
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    steps += 1
print(n, steps)""",
            output="31 5",
            point="Every while True needs a break you can prove will be reached.",
        ),
        Slide(
            title="Accumulating several values at once",
            text="One pass over the data can update many variables together: a total, a count, and the biggest value so far. No need to loop three times.",
            code=r"""total, count, biggest = 0, 0, None
for x in [4, 9, 2]:
    total += x
    count += 1
    if biggest is None or x > biggest:
        biggest = x
print(total, count, biggest, total / count)""",
            output="15 3 9 5.0",
            point="Start every accumulator before the loop, update it inside.",
        ),
        Slide(
            title="Loop invariants",
            text="An invariant is a sentence that is true before every round. Here: 'best is the largest of everything seen so far'. If it holds at the start and each round keeps it true, the answer at the end is right.",
            code=r"""nums = [3, 1, 4, 1, 5]
best = nums[0]
for i in range(1, len(nums)):
    best = max(best, nums[i])
    assert best == max(nums[: i + 1])
print(best)""",
            output="5",
            point="State what is true each round, and the loop proves itself.",
        ),
        Slide(
            title="Off-by-one traps",
            text="range(1, 4) is 1, 2, 3 and has 4 - 1 items. The last index of a list is len - 1, and index len is an error. When unsure, test with a tiny list.",
            code=r"""items = ["a", "b", "c"]
print(list(range(1, 4)))
print(items[len(items) - 1])
try:
    items[len(items)]
except IndexError as e:
    print(type(e).__name__)
print(len(range(3, 8)))""",
            output="[1, 2, 3]\nc\nIndexError\n5",
            point="stop - start is the count; the last index is len - 1.",
        ),
    ),
)
