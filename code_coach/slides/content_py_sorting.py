"""Sorting in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 48

DECK = Deck(
    id="py-sorting",
    title="Sorting in Depth",
    language="python",
    blurb="sorted vs sort, key functions, stability, several keys, sorting dicts and objects, natural order, bisect and cost.",
    slides=(
        Slide(
            title="sorted vs list.sort",
            text="sorted() takes any iterable and returns a new list, leaving the original alone. list.sort() sorts the list in place and returns None.",
            code=r"""nums = [3, 1, 2]
s = sorted(nums)
print(s, nums)
r = nums.sort()
print(r, nums)
print(sorted("bca"))""",
            output="[1, 2, 3] [3, 1, 2]\nNone [1, 2, 3]\n['a', 'b', 'c']",
            point="sorted(x) makes a new list; x.sort() changes x and returns None.",
        ),
        Slide(
            title="key= with len, lower and abs",
            text="key is a function called once on each item; items are then ordered by what it returns. The items themselves are not changed.",
            code=r"""words = ["pear", "fig", "banana"]
print(sorted(words, key=len))
print(sorted(["b", "A", "c"], key=str.lower))
print(sorted([-5, 2, -1], key=abs))""",
            output="['fig', 'pear', 'banana']\n['A', 'b', 'c']\n[-1, 2, -5]",
            point="Sort by a computed value, keep the original items.",
        ),
        Slide(
            title="reverse=True",
            text="reverse=True gives biggest first. It also keeps equal items in their original order, so it is not the same as reversing the sorted result.",
            code=r"""print(sorted([3, 1, 2], reverse=True))
words = ["pear", "fig", "banana"]
print(sorted(words, key=len, reverse=True))
print(sorted(["bb", "aa", "c"], key=len, reverse=True))""",
            output="[3, 2, 1]\n['banana', 'pear', 'fig']\n['bb', 'aa', 'c']",
            point="reverse=True keeps ties in their original order.",
        ),
        Slide(
            title="Stability: sort in two passes",
            text="Python's sort is stable: items that compare equal stay in their earlier order. So to sort by age and then name within each age, sort by the minor key first, then the major key.",
            code=r"""people = [("Bo", 30), ("Al", 25), ("Cy", 30), ("Di", 25)]
by_name = sorted(people)
by_age = sorted(by_name, key=lambda p: p[1])
print(by_age)""",
            output="[('Al', 25), ('Di', 25), ('Bo', 30), ('Cy', 30)]",
            point="Sort by the least important key first, the most important last.",
        ),
        Slide(
            title="Tuple keys, mixed directions",
            text="A key can be a tuple, so several keys are compared in order. To get one descending and another ascending, negate the number.",
            code=r"""people = [("Bo", 30), ("Al", 25), ("Cy", 30), ("Di", 25)]
print(sorted(people, key=lambda p: (-p[1], p[0])))""",
            output="[('Bo', 30), ('Cy', 30), ('Al', 25), ('Di', 25)]",
            point="key=(-age, name) means oldest first, then A to Z.",
        ),
        Slide(
            title="Sorting a dict by value",
            text="Sorting a dict's items with a key on the value gives pairs in value order. Wrap in dict() to rebuild a dict, or use max with key for just the top one.",
            code=r"""scores = {"a": 3, "b": 1, "c": 2}
print(sorted(scores.items(), key=lambda kv: kv[1]))
print(dict(sorted(scores.items(), key=lambda kv: kv[1], reverse=True)))
print(sorted(scores, key=scores.get))
print(max(scores, key=scores.get))""",
            output="[('b', 1), ('c', 2), ('a', 3)]\n{'a': 3, 'c': 2, 'b': 1}\n['b', 'c', 'a']\na",
            point="key=d.get sorts the keys by their values.",
        ),
        Slide(
            title="Sorting objects with attrgetter",
            text="operator.attrgetter('age') makes a key function that reads that attribute. Give it several names to sort by several attributes.",
            code=r"""from dataclasses import dataclass
from operator import attrgetter
@dataclass
class P:
    name: str
    age: int
ps = [P("Bo", 30), P("Al", 25)]
print([p.name for p in sorted(ps, key=attrgetter("age"))])
print([p.name for p in sorted(ps, key=attrgetter("age", "name"), reverse=True)])""",
            output="['Al', 'Bo']\n['Bo', 'Al']",
            point="attrgetter('a', 'b') is a ready-made tuple key.",
        ),
        Slide(
            title="Strings sort by code point",
            text="Text is compared character by character by its code number, and every capital letter comes before every lowercase letter. Use key=str.casefold for a human order.",
            code=r"""print(sorted(["banana", "Cherry", "apple"]))
print("Z" < "a")
print(sorted(["banana", "Cherry", "apple"], key=str.casefold))
print(sorted(["b", "B", "a", "A"]))""",
            output="['Cherry', 'apple', 'banana']\nTrue\n['apple', 'banana', 'Cherry']\n['A', 'B', 'a', 'b']",
            point="Plain sorted() puts uppercase first; casefold fixes it.",
        ),
        Slide(
            title="Natural sort: file2 before file10",
            text="As text, 'file10' sorts before 'file2' because '1' is less than '2'. A key that splits out the digits and turns them into ints gives the order a person expects.",
            code=r"""import re
def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]
files = ["file10", "file2", "file1"]
print(sorted(files))
print(sorted(files, key=natural))""",
            output="['file1', 'file10', 'file2']\n['file1', 'file2', 'file10']",
            point="Turn digit runs into ints in the key for natural order.",
        ),
        Slide(
            title="min, max and heapq.nsmallest",
            text="min and max take a key as well. For the n best you can sort, or use heapq.nsmallest and nlargest, which also take a key. Ties keep their earlier items first.",
            code=r"""import heapq
words = ["pear", "fig", "banana", "kiwi"]
print(min(words, key=len))
print(max(words, key=len))
print(heapq.nsmallest(2, words, key=len))
print(heapq.nlargest(1, words, key=len))""",
            output="fig\nbanana\n['fig', 'pear']\n['banana']",
            point="min/max/nsmallest all accept key=.",
        ),
        Slide(
            title="sorted() of a dict gives its keys",
            text="A dict iterates over its keys, so sorted(d) is the keys in order. Ask for values() or items() when you want those.",
            code=r"""d = {"b": 2, "a": 1}
print(sorted(d))
print(sorted(d.values()))
print(sorted(d.items()))
print(list(d))""",
            output="['a', 'b']\n[1, 2]\n[('a', 1), ('b', 2)]\n['b', 'a']",
            point="sorted(d) is sorted(d.keys()).",
        ),
        Slide(
            title="bisect.insort keeps order",
            text="Inserting into an already sorted list with bisect.insort finds the right spot by binary search and puts the item there, so the list stays sorted. bisect_left and bisect_right tell you where.",
            code=r"""import bisect
a = [1, 3, 5]
bisect.insort(a, 4)
print(a)
bisect.insort(a, 3)
print(a)
print(bisect.bisect_left(a, 4), bisect.bisect_right(a, 3))""",
            output="[1, 3, 4, 5]\n[1, 3, 3, 4, 5]\n3 3",
            point="insort finds the spot in O(log n), the shift costs O(n).",
        ),
        Slide(
            title="The cost of sorting",
            text="Sorting n items takes about n log n steps, so doubling the data a bit more than doubles the time. The key function is called once per item, not once per comparison.",
            code=r"""calls = []
def k(x):
    calls.append(x)
    return -x
result = sorted([3, 1, 2], key=k)
print(result)
print(calls)
print(len(calls))""",
            output="[3, 2, 1]\n[3, 1, 2]\n3",
            point="n log n; and key runs just n times, so it is cheap to add.",
        ),
        Slide(
            title="Sorting lists that contain None",
            text="None cannot be ordered against numbers: sorted raises a TypeError. A tuple key such as (x is None, x) pushes the Nones to one end and never compares None with a number.",
            code=r"""data = [3, None, 1, None, 2]
try:
    sorted(data)
except TypeError as e:
    print(type(e).__name__)
print(sorted(data, key=lambda x: (x is None, x)))
print(sorted(data, key=lambda x: (x is not None, x)))""",
            output="TypeError\n[1, 2, 3, None, None]\n[None, None, 1, 2, 3]",
            point="Key (x is None, x) sorts the Nones last.",
        ),
        Slide(
            title="itemgetter: sort by column",
            text="operator.itemgetter(1) makes a key that picks item 1, and itemgetter(1, 0) picks two. To order one list by another, zip them and sort the pairs.",
            code=r"""from operator import itemgetter
rows = [("b", 2), ("a", 2), ("c", 1)]
print(sorted(rows, key=itemgetter(1, 0)))
names = ["x", "y", "z"]
scores = [9, 7, 8]
print([n for _, n in sorted(zip(scores, names))])""",
            output="[('c', 1), ('a', 2), ('b', 2)]\n['y', 'z', 'x']",
            point="itemgetter(1, 0) sorts by column 1, then column 0.",
        ),
    ),
)
