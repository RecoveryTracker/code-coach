"""Backtracking in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 131

DECK = Deck(
    id="py-backtracking",
    title="Backtracking in Depth",
    language="python",
    blurb="Choose, explore, unchoose: permutations, subsets, queens, parentheses, grids and pruning.",
    slides=(
        Slide(
            title="Choose, explore, unchoose",
            text="Backtracking builds an answer one choice at a time. Make a choice, explore everything that follows, then undo the choice so the next one starts clean.",
            code=r"""def go(path):
    if len(path) == 2:
        print("".join(path)); return
    for ch in "ab":
        path.append(ch)   # choose
        go(path)          # explore
        path.pop()        # unchoose
go([])""",
            output="aa\nab\nba\nbb",
            point="Every append is matched by a pop.",
        ),
        Slide(
            title="Permutations",
            text="At each level pick one item from what is left. When nothing is left, the path is a full ordering. Here each call gets fresh lists, so there is nothing to undo.",
            code=r"""out = []
def go(path, rest):
    if not rest: out.append(path); return
    for i in range(len(rest)):
        go(path + [rest[i]], rest[:i] + rest[i + 1:])
go([], [1, 2, 3])
print(out)""",
            output="[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]",
            point="n items give n! permutations.",
        ),
        Slide(
            title="Combinations of k",
            text="Order does not matter, so only move forward: after picking x, later picks must be bigger than x. A start index enforces that.",
            code=r"""out = []
def go(start, path):
    if len(path) == 2: out.append(path[:]); return
    for x in range(start, 5):
        path.append(x); go(x + 1, path); path.pop()
go(1, [])
print(out)""",
            output="[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]",
            point="A start index stops the same set appearing in two orders.",
        ),
        Slide(
            title="Subsets with duplicates",
            text="Sort first. Inside one loop, skip a value equal to the one before it, because it would only repeat the subsets already made. Copy the path with path[:] when you save it.",
            code=r"""nums = sorted([1, 2, 2]); out = []
def go(start, path):
    out.append(path[:])
    for i in range(start, len(nums)):
        if i > start and nums[i] == nums[i - 1]: continue
        path.append(nums[i]); go(i + 1, path); path.pop()
go(0, [])
print(out)""",
            output="[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]",
            point="Sorted plus 'skip equal neighbours at the same level'.",
        ),
        Slide(
            title="Combination sum with reuse",
            text="The same number may be used again, so recurse with the same index instead of the next one. Stop when the remainder hits 0 and skip numbers that are too big.",
            code=r"""out = []
def go(start, path, left):
    if left == 0: out.append(path[:]); return
    for i in range(start, len(c)):
        if c[i] <= left:
            path.append(c[i]); go(i, path, left - c[i]); path.pop()
c = [2, 3, 6, 7]; go(0, [], 7)
print(out)""",
            output="[[2, 2, 3], [7]]",
            point="Reuse allowed: recurse with i. No reuse: with i + 1.",
        ),
        Slide(
            title="N-queens: counting solutions",
            text="Place one queen per row. A column is safe if no earlier queen shares it or sits on a diagonal, which means the column gap equals the row gap.",
            code=r"""def queens(n, placed=()):
    r = len(placed)
    if r == n: return 1
    return sum(queens(n, placed + (c,)) for c in range(n)
               if all(c != p and abs(c - p) != r - i for i, p in enumerate(placed)))
print(queens(4), queens(5))""",
            output="2 10",
            point="Same diagonal means |column gap| == |row gap|.",
        ),
        Slide(
            title="Balanced parentheses for n = 3",
            text="You may add an open bracket while fewer than n are used, and a close bracket only while there are more opens than closes. That rule alone makes every answer valid.",
            code=r"""out = []
def go(s, opn, close):
    if len(s) == 6: out.append(s); return
    if opn < 3: go(s + "(", opn + 1, close)
    if close < opn: go(s + ")", opn, close + 1)
go("", 0, 0)
print(out)""",
            output="['((()))', '(()())', '(())()', '()(())', '()()()']",
            point="Only generate valid prefixes, never fix up bad ones.",
        ),
        Slide(
            title="Word search on a tiny grid",
            text="From each cell, try the four neighbours that match the next letter. Mark the cell used while exploring and unmark it afterwards, so other paths may use it.",
            code=r"""g = ["AB", "CD"]
def go(r, c, w, seen):
    if not w: return True
    if (r, c) in seen or not (0 <= r < 2 and 0 <= c < 2) or g[r][c] != w[0]: return False
    seen.add((r, c))     # choose
    ok = any(go(r + a, c + b, w[1:], seen) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)))
    seen.remove((r, c))  # unchoose
    return ok
print(go(0, 0, "ABDC", set()), go(0, 0, "ABCD", set()))""",
            output="True False",
            point="Mark visited on the way in, unmark on the way out.",
        ),
        Slide(
            title="Letter combinations of a phone number",
            text="Each digit maps to some letters. At digit i, try every letter for it and move to digit i + 1. The path is as long as the digit string.",
            code=r"""m = {"2": "abc", "3": "def"}
digits = "23"; out = []
def go(i, s):
    if i == len(digits): out.append(s); return
    for ch in m[digits[i]]: go(i + 1, s + ch)
go(0, "")
print(out)""",
            output="['ad', 'ae', 'af', 'bd', 'be', 'bf', 'cd', 'ce', 'cf']",
            point="One level per digit, one branch per letter.",
        ),
        Slide(
            title="Palindrome partitioning",
            text="Cut the string into pieces that are all palindromes. At position i, try each end j; if s[i:j] reads the same backwards, keep it and carry on from j.",
            code=r"""s = "aab"; out = []
def go(i, path):
    if i == len(s): out.append(path[:]); return
    for j in range(i + 1, len(s) + 1):
        if s[i:j] == s[i:j][::-1]:
            path.append(s[i:j]); go(j, path); path.pop()
go(0, [])
print(out)""",
            output="[['a', 'a', 'b'], ['aa', 'b']]",
            point="Only branch on pieces that pass the test.",
        ),
        Slide(
            title="Pruning: stop early",
            text="If a partial answer can already never succeed, do not go deeper. Here, picking up to 3 numbers from 1 to 5 with a running total of at most 4, a break in the sorted loop skips almost the whole tree.",
            code=r"""def go(start, total, size, prune):
    n = 1
    if size < 3:
        for x in range(start, 6):
            if prune and total + x > 4: break
            n += go(x + 1, total + x, size + 1, prune)
    return n
print(go(1, 0, 0, False), go(1, 0, 0, True))""",
            output="26 7",
            point="Pruning cuts whole branches, not just single steps.",
        ),
        Slide(
            title="Counting the calls",
            text="The number of calls tells you the real cost. For permutations of n items it grows by roughly a factor of n each time n goes up by one.",
            code=r"""def calls(rest):
    return 1 + sum(calls(rest[:i] + rest[i + 1:]) for i in range(len(rest)))
for n in range(1, 6):
    print(n, calls(list(range(n))))""",
            output="1 2\n2 5\n3 16\n4 65\n5 326",
            point="Count calls to see how fast a search blows up.",
        ),
        Slide(
            title="Constraint check (sudoku style)",
            text="A sudoku solver tries a digit in an empty cell, checks the row, column and box, and backs out if it breaks a rule. This tiny 4 by 4 check is the heart of it.",
            code=r"""g = [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 3, 0], [0, 0, 0, 4]]
def ok(r, c, d):
    row = d not in g[r]
    col = all(g[i][c] != d for i in range(4))
    box = all(g[i][j] != d for i in range(r // 2 * 2, r // 2 * 2 + 2) for j in range(c // 2 * 2, c // 2 * 2 + 2))
    return row and col and box
print(ok(0, 1, 1), ok(0, 1, 2), ok(3, 2, 3), ok(1, 3, 3))""",
            output="False True False True",
            point="Check the rules before placing; undo if a later cell fails.",
        ),
        Slide(
            title="Why backtracking is exponential",
            text="With a choice at every level the number of leaves multiplies: 2 ** n subsets, n! orderings. Pruning helps in practice, but the worst case stays huge, so these only work for small n.",
            code=r"""from math import factorial
for n in (5, 10, 20):
    print(n, 2 ** n, factorial(n))""",
            output="5 32 120\n10 1024 3628800\n20 1048576 2432902008176640000",
            point="Subsets are 2**n, orderings are n!. Keep n small.",
        ),
        Slide(
            title="Stop at the first answer",
            text="If you only need to know whether any answer exists, return True as soon as one branch succeeds. The 'or' stops trying other branches the moment one works.",
            code=r"""nums = [3, 34, 4, 12, 5, 2]
def has(i, left):
    if left == 0: return True
    if i == len(nums) or left < 0: return False
    return has(i + 1, left - nums[i]) or has(i + 1, left)
print(has(0, 9), has(0, 30))""",
            output="True False",
            point="Return True up the stack to cut the search short.",
        ),
    ),
)
