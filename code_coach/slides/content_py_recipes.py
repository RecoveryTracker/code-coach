"""operator and itertools Recipes: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 108

DECK = Deck(
    id="py-recipes",
    title="operator and itertools Recipes",
    language="python",
    blurb="Small ready-made tools from operator and itertools: getters, batching, running maximums, filtering and flattening.",
    slides=(
        Slide(
            title="operator.add and mul with reduce",
            text="The operator module has a function for every operator. They are handy where a function is needed, such as reduce.",
            code=r"""import operator
from functools import reduce
nums = [2, 3, 4]
print(reduce(operator.add, nums))
print(reduce(operator.mul, nums))
print(operator.sub(10, 3))""",
            output="9\n24\n7",
            point="operator.add is the + sign as a function you can pass around.",
        ),
        Slide(
            title="itemgetter: several fields at once",
            text="itemgetter(0, 2) builds a function that pulls positions 0 and 2 out of anything and returns them as a tuple. With a single key it returns just that one value.",
            code=r"""from operator import itemgetter
row = ("Ann", 31, "Oslo")
pick = itemgetter(0, 2)
print(pick(row))
print(itemgetter("b")({"a": 1, "b": 2}))""",
            output="('Ann', 'Oslo')\n2",
            point="itemgetter works on lists, tuples and dicts, and is a fast key for sorted().",
        ),
        Slide(
            title="attrgetter with dotted names",
            text="attrgetter reads attributes, and a dotted name follows a chain of them. Give it several names to get a tuple.",
            code=r"""from operator import attrgetter
from types import SimpleNamespace as NS
p = NS(name="Bo", addr=NS(city="Rome"))
print(attrgetter("addr.city")(p))
print(attrgetter("name", "addr.city")(p))""",
            output="Rome\n('Bo', 'Rome')",
            point="attrgetter('a.b') means x.a.b, ready to use as a key.",
        ),
        Slide(
            title="methodcaller: call a method by name",
            text="methodcaller('upper') builds a function that calls .upper() on whatever it receives. Extra arguments are passed along to the method.",
            code=r"""from operator import methodcaller
up = methodcaller("upper")
print(up("abc"))
pad = methodcaller("zfill", 5)
print(list(map(pad, ["7", "42"])))""",
            output="ABC\n['00007', '00042']",
            point="methodcaller is a tidy alternative to a lambda that only calls one method.",
        ),
        Slide(
            title="itertools.batched: chunks",
            text="batched(items, n) yields tuples of n items, with a shorter last one if needed. It is new in Python 3.12, so older versions need a hand-made chunk loop.",
            code=r"""from itertools import batched
print(list(batched("ABCDEFG", 3)))
for chunk in batched(range(5), 2):
    print(chunk)""",
            output="[('A', 'B', 'C'), ('D', 'E', 'F'), ('G',)]\n(0, 1)\n(2, 3)\n(4,)",
            point="batched (3.12+) splits any iterable into fixed-size pieces.",
        ),
        Slide(
            title="pairwise: neighbours",
            text="pairwise gives every item together with the next one. That makes differences between neighbours easy.",
            code=r"""from itertools import pairwise
nums = [1, 4, 9, 16]
print(list(pairwise(nums)))
print([b - a for a, b in pairwise(nums)])""",
            output="[(1, 4), (4, 9), (9, 16)]\n[3, 5, 7]",
            point="pairwise([a, b, c]) gives (a, b) then (b, c).",
        ),
        Slide(
            title="accumulate with a function: running max",
            text="accumulate gives a running total by default. Give it another two-argument function, such as max, and you get a running maximum instead.",
            code=r"""from itertools import accumulate
vals = [3, 1, 4, 1, 5, 9, 2]
print(list(accumulate(vals, max)))
print(list(accumulate(vals)))""",
            output="[3, 3, 4, 4, 5, 9, 9]\n[3, 4, 8, 9, 14, 23, 25]",
            point="accumulate(items, func) keeps every step of a reduce, not just the last.",
        ),
        Slide(
            title="compress: filter with a mask",
            text="compress takes a data list and a list of selectors, and keeps the items whose selector is true. The selectors can come from any condition.",
            code=r"""from itertools import compress
names = ["a", "b", "c", "d"]
keep = [1, 0, 1, 0]
print(list(compress(names, keep)))
print(list(compress(names, [n > "b" for n in names])))""",
            output="['a', 'c']\n['c', 'd']",
            point="compress(data, mask) is a filter whose yes/no answers are already computed.",
        ),
        Slide(
            title="takewhile and dropwhile",
            text="takewhile keeps items until the test first fails, then stops. dropwhile skips items until the test first fails, then keeps everything after.",
            code=r"""from itertools import dropwhile, takewhile
nums = [1, 2, 7, 3, 9]
print(list(takewhile(lambda n: n < 5, nums)))
print(list(dropwhile(lambda n: n < 5, nums)))""",
            output="[1, 2]\n[7, 3, 9]",
            point="Both stop looking at the first failure; later small numbers like 3 do not matter.",
        ),
        Slide(
            title="starmap: unpack each tuple",
            text="map passes one item to the function. starmap unpacks each tuple into separate arguments, so a two-argument function works on a list of pairs.",
            code=r"""from itertools import starmap
from operator import mul
pairs = [(2, 5), (3, 2), (10, 3)]
print(list(starmap(pow, pairs)))
print(list(starmap(mul, pairs)))""",
            output="[32, 9, 1000]\n[10, 6, 30]",
            point="starmap(f, pairs) calls f(*pair) for every pair.",
        ),
        Slide(
            title="filterfalse: the opposite of filter",
            text="filter keeps the items where the test is true. filterfalse keeps the ones where it is false.",
            code=r"""from itertools import filterfalse
nums = range(10)
print(list(filter(lambda n: n % 3 == 0, nums)))
print(list(filterfalse(lambda n: n % 3 == 0, nums)))""",
            output="[0, 3, 6, 9]\n[1, 2, 4, 5, 7, 8]",
            point="filterfalse saves you from writing 'not' inside the test.",
        ),
        Slide(
            title="zip_longest with fillvalue",
            text="zip stops at the shortest input. zip_longest keeps going until the longest one ends, filling the gaps with a value you choose.",
            code=r"""from itertools import zip_longest
a = [1, 2, 3]
b = ["x", "y"]
print(list(zip(a, b)))
print(list(zip_longest(a, b, fillvalue="-")))""",
            output="[(1, 'x'), (2, 'y')]\n[(1, 'x'), (2, 'y'), (3, '-')]",
            point="zip drops extras silently; zip_longest keeps them.",
        ),
        Slide(
            title="product with repeat=",
            text="product(x, repeat=n) is every way to pick n items from x, with repeats allowed and order mattering. Three coin flips make 2 * 2 * 2 outcomes.",
            code=r"""from itertools import product
print(list(product("ab", repeat=2)))
print(len(list(product(range(2), repeat=3))))""",
            output="[('a', 'a'), ('a', 'b'), ('b', 'a'), ('b', 'b')]\n8",
            point="repeat=3 means the same as product(x, x, x).",
        ),
        Slide(
            title="combinations_with_replacement",
            text="Like combinations, the order does not matter. Unlike combinations, an item may be picked more than once.",
            code=r"""from itertools import combinations_with_replacement as cwr
print(list(cwr("ABC", 2)))
print(len(list(cwr(range(4), 3))))""",
            output="[('A', 'A'), ('A', 'B'), ('A', 'C'), ('B', 'B'), ('B', 'C'), ('C', 'C')]\n20",
            point="Choosing 3 from 4 with repeats gives 20 groups, not 4.",
        ),
        Slide(
            title="Flatten with chain.from_iterable",
            text="chain.from_iterable joins a list of lists into one stream, one level deep. It never builds the big list until you ask.",
            code=r"""from itertools import chain
grid = [[1, 2], [3], [4, 5, 6]]
print(list(chain.from_iterable(grid)))
print(sum(chain.from_iterable(grid)))""",
            output="[1, 2, 3, 4, 5, 6]\n21",
            point="chain.from_iterable(list_of_lists) is the standard one-level flatten.",
        ),
    ),
)
