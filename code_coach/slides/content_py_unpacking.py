"""Unpacking and Star Expressions: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 46

DECK = Deck(
    id="py-unpacking",
    title="Unpacking and Star Expressions",
    language="python",
    blurb="Tuple unpacking, swaps, *rest, nested patterns, * and ** in calls, merging dicts and joining lists.",
    slides=(
        Slide(
            title="Tuple unpacking",
            text="You can spread a tuple or list over several names in one line. The number of names must match the number of items.",
            code=r"""name, age = ("Ann", 30)
print(name, age)
x, y, z = [1, 2, 3]
print(x + y + z)""",
            output="Ann 30\n6",
            point="a, b = pair gives each item its own name.",
        ),
        Slide(
            title="Swapping and rotating",
            text="The right side is fully built before any name is assigned, so values can trade places with no temporary variable.",
            code=r"""a, b = 1, 2
a, b = b, a
print(a, b)
x, y, z = 1, 2, 3
x, y, z = z, x, y
print(x, y, z)""",
            output="2 1\n3 1 2",
            point="a, b = b, a swaps; the whole right side is read first.",
        ),
        Slide(
            title="*rest takes the leftovers",
            text="One name with a star collects whatever the other names did not take. It can sit at the start, the end, or in the middle.",
            code=r"""first, *rest = [1, 2, 3, 4]
print(first, rest)
*init, last = [1, 2, 3, 4]
print(init, last)
a, *mid, b = [1, 2, 3, 4]
print(a, mid, b)""",
            output="1 [2, 3, 4]\n[1, 2, 3] 4\n1 [2, 3] 4",
            point="Only one starred name is allowed per assignment.",
        ),
        Slide(
            title="A starred name is always a list",
            text="Whatever you unpack from - a tuple, a string, a range - the starred part is a list. If nothing is left over, it is an empty list.",
            code=r"""a, *b = (1, 2, 3)
print(b, type(b).__name__)
first, *rest = (1,)
print(rest)
x, *y = "hey"
print(y)""",
            output="[2, 3] list\n[]\n['e', 'y']",
            point="*name is a list, empty if there was nothing left.",
        ),
        Slide(
            title="Nested unpacking",
            text="The pattern on the left can mirror the shape of the data on the right, with brackets inside brackets. Each level is unpacked in turn.",
            code=r"""a, (b, c), d = 1, (2, 3), 4
print(a, b, c, d)
city, (lat, lon) = ("Oslo", (59.9, 10.7))
print(city, lat, lon)
(p, q), *tail = [(1, 2), (3, 4), (5, 6)]
print(p, q, tail)""",
            output="1 2 3 4\nOslo 59.9 10.7\n1 2 [(3, 4), (5, 6)]",
            point="Draw the same shape on the left as the data on the right.",
        ),
        Slide(
            title="Unpacking in a for loop",
            text="The loop variable can be a pattern too. That is why 'for k, v in d.items()' and 'for i, x in enumerate(...)' work, and brackets handle a pair inside a pair.",
            code=r"""pairs = [(1, "a"), (2, "b")]
for n, ch in pairs:
    print(n, ch)
for i, (n, ch) in enumerate(pairs):
    print(i, n, ch)
for k, v in {"x": 1}.items():
    print(k, v)""",
            output="1 a\n2 b\n0 1 a\n1 2 b\nx 1",
            point="Each round unpacks one item into the names you list.",
        ),
        Slide(
            title="Ignoring values with _",
            text="By habit, the name _ means 'I do not need this'. It is an ordinary variable, but readers know to skip it. Use _ for unwanted pieces and for loops that never use their counter.",
            code=r"""_, b, _ = (1, 2, 3)
print(b)
first, *_ = [1, 2, 3]
print(first)
for _ in range(2):
    print("hi")""",
            output="2\n1\nhi\nhi",
            point="_ marks a value you are deliberately ignoring.",
        ),
        Slide(
            title="* in a call",
            text="A star in front of an argument spreads a sequence into separate positional arguments. It works on any iterable, including a string, and mixes freely with normal arguments.",
            code=r"""def add(a, b, c):
    return a + b + c
args = [1, 2, 3]
print(add(*args))
print(add(*"xyz"))
print(add(1, *[2, 3]))
print(*[1, 2, 3], sep="-")""",
            output="6\nxyz\n6\n1-2-3",
            point="f(*items) passes each item as its own argument.",
        ),
        Slide(
            title="** in a call",
            text="Two stars in front of a dict spread it into keyword arguments, using the keys as the names. You can combine it with normal arguments.",
            code=r"""def greet(name, punct="!"):
    return name + punct
opts = {"name": "Ann", "punct": "?"}
print(greet(**opts))
print(greet(**{"name": "Bo"}))
print(greet("Cy", **{"punct": "."}))""",
            output="Ann?\nBo!\nCy.",
            point="f(**d) turns each key: value into key=value.",
        ),
        Slide(
            title="Merging dicts",
            text="{**a, **b} and a | b both build a new dict. When a key appears in both, the later one wins. A key keeps the position where it first appeared.",
            code=r"""a = {"x": 1, "y": 2}
b = {"y": 20, "z": 3}
print({**a, **b})
print(a | b)
print({**b, **a})
print({**a, "x": 99})""",
            output="{'x': 1, 'y': 20, 'z': 3}\n{'x': 1, 'y': 20, 'z': 3}\n{'y': 2, 'z': 3, 'x': 1}\n{'x': 99, 'y': 2}",
            point="Later dicts win on a clash; the originals are not changed.",
        ),
        Slide(
            title="Joining sequences with [*a, *b]",
            text="Stars inside a list, tuple or set display unpack the pieces right into it. You can mix in single items and join different kinds of sequence.",
            code=r"""a = [1, 2]
b = (3, 4)
print([*a, *b])
print((*a, *b))
print([*"hi", *range(2)])
print(sorted({*a, *b, 1}))""",
            output="[1, 2, 3, 4]\n(1, 2, 3, 4)\n['h', 'i', 0, 1]\n[1, 2, 3, 4]",
            point="[*a, *b] joins any iterables into one new list.",
        ),
        Slide(
            title="Wrong counts raise ValueError",
            text="Without a star, the number of names must equal the number of items. Too many or too few is a ValueError. A starred name can soak up any amount.",
            code=r"""for data in ([1, 2, 3], [1, 2], [1]):
    try:
        a, b = data
        print("ok", a, b)
    except ValueError as e:
        print(type(e).__name__)""",
            output="ValueError\nok 1 2\nValueError",
            point="Plain unpacking needs an exact match; a star is flexible.",
        ),
        Slide(
            title="Unpacking strings and dicts",
            text="Strings unpack into their characters, and a dict unpacks into its keys, in insertion order. Any iterable can be unpacked.",
            code=r"""a, b, c = "xyz"
print(a, b, c)
first, *rest = "hello"
print(first, rest)
x, y = {"k": 1, "j": 2}
print(x, y)""",
            output="x y z\nh ['e', 'l', 'l', 'o']\nk j",
            point="Anything iterable can be unpacked, not only tuples.",
        ),
        Slide(
            title="Returning several values",
            text="A function that 'returns two things' really returns one tuple, and the caller unpacks it. divmod works exactly this way.",
            code=r"""def min_max(nums):
    return min(nums), max(nums)
result = min_max([3, 1, 4])
print(result)
lo, hi = min_max([3, 1, 4])
print(lo, hi)
q, r = divmod(17, 5)
print(q, r)""",
            output="(1, 4)\n1 4\n3 2",
            point="return a, b is one tuple; unpack it at the call site.",
        ),
        Slide(
            title="zip(*pairs) undoes a zip",
            text="Starring a list of pairs into zip hands it each pair as a separate argument, so zip regroups them by position. It transposes rows into columns.",
            code=r"""pairs = [(1, "a"), (2, "b"), (3, "c")]
nums, letters = zip(*pairs)
print(nums)
print(letters)
print(list(zip(*[[1, 2], [3, 4]])))""",
            output="(1, 2, 3)\n('a', 'b', 'c')\n[(1, 3), (2, 4)]",
            point="zip(*rows) flips rows into columns.",
        ),
    ),
)
