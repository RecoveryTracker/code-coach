"""Slicing in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 44

DECK = Deck(
    id="py-slicing",
    title="Slicing in Depth",
    language="python",
    blurb="start:stop:step, negative bounds and steps, slice objects, copies, slice assignment, chunks and windows.",
    slides=(
        Slide(
            title="start:stop:step",
            text="A slice s[start:stop:step] takes items from start up to but not including stop, moving by step. The step is optional and defaults to 1.",
            code=r"""s = "abcdefgh"
print(s[2:5])
print(s[1:7:2])
print(s[:3])
print(s[5:])""",
            output="cde\nbdf\nabc\nfgh",
            point="The stop index is excluded; the step is optional.",
        ),
        Slide(
            title="Omitted parts",
            text="Leave out start and it means 'from the beginning'. Leave out stop and it means 'to the end'. s[:] is the whole thing.",
            code=r"""s = "abcdef"
print(s[:])
print(s[::2])
print(s[2:])
print(s[:-1])""",
            output="abcdef\nace\ncdef\nabcde",
            point="An empty slot means 'as far as possible' in that direction.",
        ),
        Slide(
            title="Negative indexes",
            text="A negative index counts from the end: -1 is the last item. In a slice this makes 'the last three' and 'all but the last two' easy to write.",
            code=r"""s = "abcdef"
print(s[-3:])
print(s[-4:-1])
print(s[:-2])
print(s[-1])""",
            output="def\ncde\nabcd\nf",
            point="s[-n:] is the last n; s[:-n] is everything except the last n.",
        ),
        Slide(
            title="Negative steps",
            text="A negative step walks backwards, so the default start becomes the end and the default stop becomes 'before the beginning'. Reading right to left, start must be to the right of stop.",
            code=r"""s = "abcdef"
print(s[::-1])
print(s[5:1:-1])
print(s[::-2])
print(s[1::-1])""",
            output="fedcba\nfedc\nfdb\nba",
            point="With a negative step, go from a high index down to a low one.",
        ),
        Slide(
            title="Slices never raise",
            text="A single index out of range raises IndexError, but a slice quietly clips to what exists. An impossible slice just gives an empty result.",
            code=r"""nums = [1, 2, 3]
print(nums[1:100])
print(nums[10:])
print(nums[-100:2])
try:
    nums[10]
except IndexError as e:
    print(type(e).__name__)""",
            output="[2, 3]\n[]\n[1, 2]\nIndexError",
            point="Slice bounds are forgiving; single indexes are not.",
        ),
        Slide(
            title="Reversing with [::-1]",
            text="s[::-1] makes a reversed copy of a string, list or tuple. It is the quickest way to test for a palindrome.",
            code=r"""w = "level"
print(w == w[::-1])
print("hello"[::-1])
print([1, 2, 3][::-1])""",
            output="True\nolleh\n[3, 2, 1]",
            point="[::-1] gives a reversed copy and leaves the original alone.",
        ),
        Slide(
            title="Every n-th item",
            text="A step picks every n-th item. Start at 0 for the even positions or at 1 for the odd ones, and combine with start and stop to pick a stretch.",
            code=r"""nums = list(range(10))
print(nums[::3])
print(nums[1::2])
print(nums[::2])
print(nums[2:9:3])""",
            output="[0, 3, 6, 9]\n[1, 3, 5, 7, 9]\n[0, 2, 4, 6, 8]\n[2, 5, 8]",
            point="[start::n] takes every n-th item from start.",
        ),
        Slide(
            title="slice objects",
            text="The three numbers in brackets are really a slice object. You can build one with slice(), give it a name, and reuse it on different sequences.",
            code=r"""sl = slice(1, 5, 2)
data = list("abcdefg")
print(data[sl])
print("hello world"[sl])
print(sl.start, sl.stop, sl.step)
print(data[slice(None, 3)])""",
            output="['b', 'd']\nel\n1 5 2\n['a', 'b', 'c']",
            point="slice(a, b, c) is what a[a:b:c] builds; None means omitted.",
        ),
        Slide(
            title="A slice is a shallow copy",
            text="Slicing a list gives a new list, but the items inside are the same objects. Adding to the copy leaves the original alone; changing a shared inner list shows in both.",
            code=r"""a = [[1], [2], [3]]
b = a[:]
b.append([4])
print(len(a), len(b))
b[0].append(99)
print(a[0])
print(b is a, b[0] is a[0])""",
            output="3 4\n[1, 99]\nFalse True",
            point="a[:] copies the list, not the things inside it.",
        ),
        Slide(
            title="Slice assignment grows and shrinks",
            text="You can assign a list to a slice. The new list does not need to be the same length: the list grows or shrinks to fit. An empty slice [i:i] inserts.",
            code=r"""nums = [1, 2, 3, 4, 5]
nums[1:3] = [20, 30, 40]
print(nums)
nums[1:4] = []
print(nums)
nums[1:1] = [7, 8]
print(nums)""",
            output="[1, 20, 30, 40, 4, 5]\n[1, 4, 5]\n[1, 7, 8, 4, 5]",
            point="nums[a:b] = items replaces that stretch with any number of items.",
        ),
        Slide(
            title="del with a slice",
            text="del removes a slice in place. With a step it removes every n-th item. Compare with a copy: del changes the list you already have.",
            code=r"""nums = list(range(10))
del nums[2:5]
print(nums)
del nums[::2]
print(nums)""",
            output="[0, 1, 5, 6, 7, 8, 9]\n[1, 6, 8]",
            point="del a[i:j] deletes in place; no new list is made.",
        ),
        Slide(
            title="Strings, tuples and ranges",
            text="Every sequence can be sliced. Strings give strings, tuples give tuples, and slicing a range gives a smaller range, not a list.",
            code=r"""print("python"[1:4])
print((1, 2, 3, 4)[1:3])
r = range(10)[2:8:2]
print(r)
print(list(r))
print(list(range(10)[::-3]))""",
            output="yth\n(2, 3)\nrange(2, 8, 2)\n[2, 4, 6]\n[9, 6, 3, 0]",
            point="A slice of a sequence has the same type as the sequence.",
        ),
        Slide(
            title="Slicing with len arithmetic",
            text="Use len to cut at the half or to take the last n items. But beware n = 0: s[-0:] is the same as s[0:], the whole thing, not nothing.",
            code=r"""s = "abcdefgh"
half = len(s) // 2
print(s[:half], s[half:])
print(s[:len(s) - 3])
print(s[len(s) - 3:])
print(s[-0:])""",
            output="abcd efgh\nabcde\nfgh\nabcdefgh",
            point="s[-n:] fails for n = 0; use s[len(s) - n:] if n can be 0.",
        ),
        Slide(
            title="Chunking with a comprehension",
            text="Step a counter by the chunk size and slice from it. The last chunk is simply shorter, because slices clip at the end.",
            code=r"""data = list(range(7))
size = 3
chunks = [data[i:i + size] for i in range(0, len(data), size)]
print(chunks)
print(["abcdefg"[i:i + 2] for i in range(0, 7, 2)])""",
            output="[[0, 1, 2], [3, 4, 5], [6]]\n['ab', 'cd', 'ef', 'g']",
            point="range(0, len, size) gives each chunk's starting index.",
        ),
        Slide(
            title="Sliding windows",
            text="To look at every run of k neighbours, slide the start by one each time. There are len - k + 1 windows.",
            code=r"""data = [1, 2, 3, 4, 5]
k = 3
wins = [data[i:i + k] for i in range(len(data) - k + 1)]
print(wins)
print([sum(w) for w in wins])
print(len(wins))""",
            output="[[1, 2, 3], [2, 3, 4], [3, 4, 5]]\n[6, 9, 12]\n3",
            point="len - k + 1 windows of size k.",
        ),
    ),
)
