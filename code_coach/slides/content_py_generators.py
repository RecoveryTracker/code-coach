"""Generators in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 56

DECK = Deck(
    id="py-generators",
    title="Generators in Depth",
    language="python",
    blurb="Pausing with yield, send and return values, pipelines, infinite streams, yield from, close and single use.",
    slides=(
        Slide(
            title="yield pauses a function",
            text="Calling a generator function runs none of its body. Each next() runs it until the next yield, hands out that value, and freezes right there.",
            code=r"""def gen():
    print("start")
    yield 1
    print("middle")
    yield 2
    print("end")
g = gen()
print("created")
print(next(g))
print(next(g))""",
            output="created\nstart\n1\nmiddle\n2",
            point="Nothing runs until the first next(); it stops at each yield.",
        ),
        Slide(
            title="State survives between next() calls",
            text="Local variables stay alive while the generator is paused. Each generator object made from the same function has its own separate state.",
            code=r"""def counter():
    n = 0
    while True:
        n += 1
        yield n
c = counter()
print(next(c), next(c), next(c))
d = counter()
print(next(d))
print(next(c))""",
            output="1 2 3\n1\n4",
            point="Every call to the function gives a fresh generator with its own locals.",
        ),
        Slide(
            title="return becomes StopIteration.value",
            text="When a generator finishes, next() raises StopIteration. If the function used 'return value', that value rides along in the exception's .value.",
            code=r"""def g():
    yield 1
    return "done"
it = g()
print(next(it))
try:
    next(it)
except StopIteration as e:
    print("value", e.value)""",
            output="1\nvalue done",
            point="A for loop hides StopIteration; next() lets you see it and its value.",
        ),
        Slide(
            title="send() into a generator",
            text="yield is also an expression: g.send(x) resumes the generator and makes the paused yield evaluate to x. The first call must be next(), which runs it to its first yield (priming).",
            code=r"""def acc():
    total = 0
    while True:
        x = yield total
        total += x
a = acc()
print(next(a))
print(a.send(5))
print(a.send(10))""",
            output="0\n5\n15",
            point="send(value) resumes the generator and returns the next yielded value.",
        ),
        Slide(
            title="Generator pipelines",
            text="Chain small generators: each one takes another as input and yields processed items. Nothing is stored in between; items flow through one at a time.",
            code=r"""def nonblank(lines):
    for s in lines:
        if s.strip():
            yield s
def to_int(items):
    for s in items:
        yield int(s)
raw = ["3", " ", "5", "", "8"]
print(list(to_int(nonblank(raw))))""",
            output="[3, 5, 8]",
            point="read -> filter -> transform, each step a tiny generator.",
        ),
        Slide(
            title="Infinite generators with islice",
            text="A generator can run forever because it only produces a value when asked. itertools.islice takes a slice of any iterator, so you can use a stream safely.",
            code=r"""from itertools import islice
def evens():
    n = 0
    while True:
        yield n
        n += 2
print(list(islice(evens(), 5)))
print(list(islice(evens(), 2, 5)))""",
            output="[0, 2, 4, 6, 8]\n[4, 6, 8]",
            point="islice(gen, stop) or islice(gen, start, stop) tames an endless stream.",
        ),
        Slide(
            title="Generator expression vs list comp",
            text="A list comprehension does all its work immediately. A generator expression does none until something asks for a value, and then only one at a time.",
            code=r"""def noisy(x):
    print("calc", x)
    return x * x
lst = [noisy(x) for x in (1, 2)]
print("list built")
gen = (noisy(x) for x in (3, 4))
print("gen built")
print(next(gen))""",
            output="calc 1\ncalc 2\nlist built\ngen built\ncalc 3\n9",
            point="[ ] computes everything now; ( ) computes on demand.",
        ),
        Slide(
            title="yield from and its return value",
            text="yield from hands every value of another iterable out to the caller. If that is a generator, the expression itself evaluates to its return value.",
            code=r"""def inner():
    yield 1
    yield 2
    return "inner done"
def outer():
    r = yield from inner()
    print(r)
    yield 3
print(list(outer()))""",
            output="inner done\n[1, 2, 3]",
            point="yield from delegates, and gives back the sub-generator's return.",
        ),
        Slide(
            title="close() runs finally",
            text="Calling close() raises GeneratorExit at the paused yield, so any finally block runs and cleanup happens. It does the same when the generator is thrown away.",
            code=r"""def g():
    try:
        yield 1
        yield 2
    finally:
        print("cleanup")
it = g()
print(next(it))
it.close()
print("closed")""",
            output="1\ncleanup\nclosed",
            point="Put cleanup in finally and close() will trigger it.",
        ),
        Slide(
            title="A sliding-window generator",
            text="Keep the last k items in a deque with maxlen, and yield a copy whenever it is full. Old items fall off the back automatically.",
            code=r"""from collections import deque
def windows(seq, k):
    w = deque(maxlen=k)
    for x in seq:
        w.append(x)
        if len(w) == k:
            yield list(w)
print(list(windows([1, 2, 3, 4], 3)))""",
            output="[[1, 2, 3], [2, 3, 4]]",
            point="deque(maxlen=k) plus yield gives windows over any stream.",
        ),
        Slide(
            title="A running average generator",
            text="A generator can carry a running total in a local variable and yield an updated answer for every input, without keeping the inputs.",
            code=r"""def running(nums):
    total = 0
    for i, x in enumerate(nums, 1):
        total += x
        yield total / i
print(list(running([10, 20, 0])))""",
            output="[10.0, 15.0, 10.0]",
            point="One variable of state is enough; the data is never stored.",
        ),
        Slide(
            title="itertools.chain with generators",
            text="chain joins several iterables end to end without making a combined list. chain.from_iterable does the same for an iterable of iterables.",
            code=r"""from itertools import chain
def a():
    yield 1
    yield 2
def b():
    yield from (3, 4)
print(list(chain(a(), b())))
print(list(chain.from_iterable(g() for g in (a, b))))""",
            output="[1, 2, 3, 4]\n[1, 2, 3, 4]",
            point="chain(x, y) walks x then y, lazily.",
        ),
        Slide(
            title="Generators are single-use",
            text="Once a generator is used up, it stays empty; looping over it again gives nothing. To go again, make a new one by calling the function or rebuilding the expression.",
            code=r"""g = (x * 2 for x in range(3))
print(list(g))
print(list(g))
print(sum(g))
g = (x * 2 for x in range(3))
print(sum(g))""",
            output="[0, 2, 4]\n[]\n0\n6",
            point="A used-up generator is empty, not an error.",
        ),
        Slide(
            title="Memory intuition",
            text="A list of a million numbers holds all million at once. A generator holds one at a time and the code to make the next. So sum over a generator needs almost no memory, and first-match searches stop early.",
            code=r"""total = sum(x for x in range(1_000_000))
print(total)
first = next(x for x in range(10**12) if x > 3)
print(first)""",
            output="499999500000\n4",
            point="Use a generator when you only need to pass over the values once.",
        ),
        Slide(
            title="The states of a generator",
            text="inspect.getgeneratorstate tells where a generator is in its life: created (not started), suspended (paused at a yield), or closed (finished).",
            code=r"""from inspect import getgeneratorstate as st
def g():
    yield 1
it = g()
print(st(it))
next(it)
print(st(it))
list(it)
print(st(it))""",
            output="GEN_CREATED\nGEN_SUSPENDED\nGEN_CLOSED",
            point="Created, suspended, closed: the three stages of a generator.",
        ),
    ),
)
