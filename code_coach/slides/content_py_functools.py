"""functools in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 107

DECK = Deck(
    id="py-functools",
    title="functools in Depth",
    language="python",
    blurb="partial, reduce, caching, wraps, total_ordering, singledispatch and the other tools in functools.",
    slides=(
        Slide(
            title="partial: fix the first arguments",
            text="partial(f, 2, 3) makes a new function with the first arguments already filled in. Calling it supplies the rest.",
            code=r"""from functools import partial
def volume(l, w, h):
    return l * w * h
flat = partial(volume, 2, 3)
print(flat(4))
print(flat(10))""",
            output="24\n60",
            point="partial remembers some arguments so you only pass the others later.",
        ),
        Slide(
            title="partial with keyword arguments",
            text="You can fix a keyword argument too. The caller can still override it by passing the keyword again.",
            code=r"""from functools import partial
int2 = partial(int, base=2)
print(int2("101"))
print(int2("1111"))
print(int2("101", base=8))""",
            output="5\n15\n65",
            point="A partial's fixed keyword is only a default; a later call can replace it.",
        ),
        Slide(
            title="reduce with an initial value",
            text="reduce folds a list into one value by calling a function on the running result and the next item. A third argument is the starting value, and it is also the answer for an empty list.",
            code=r"""from functools import reduce
nums = [1, 2, 3, 4]
print(reduce(lambda a, b: a + b, nums))
print(reduce(lambda a, b: a + b, nums, 100))
print(reduce(lambda a, b: a + b, [], 0))""",
            output="10\n110\n0",
            point="Give reduce a starting value so an empty list does not raise an error.",
        ),
        Slide(
            title="lru_cache(maxsize) and cache_info",
            text="lru_cache remembers results so a repeated call is answered without running the function. With maxsize=2 it keeps only the two most recently used results. cache_info() reports hits and misses.",
            code=r"""from functools import lru_cache
@lru_cache(maxsize=2)
def sq(n):
    return n * n
sq(1); sq(2); sq(1); sq(3)
print(sq.cache_info())""",
            output="CacheInfo(hits=1, misses=3, maxsize=2, currsize=2)",
            point="A hit is a remembered answer; a miss means the function really ran.",
        ),
        Slide(
            title="cache and cache_clear",
            text="functools.cache is an unbounded cache (3.9+), so maxsize shows as None. cache_clear() empties it and resets the counters.",
            code=r"""from functools import cache
@cache
def double(n):
    return n * 2
double(4); double(4)
print(double.cache_info())
double.cache_clear()
print(double.cache_info())""",
            output="CacheInfo(hits=1, misses=1, maxsize=None, currsize=1)\nCacheInfo(hits=0, misses=0, maxsize=None, currsize=0)",
            point="cache never forgets by itself; call cache_clear() when the stored answers go stale.",
        ),
        Slide(
            title="cached_property: compute once",
            text="A cached_property runs its method the first time you read it, then stores the answer on the instance. Later reads skip the method.",
            code=r"""from functools import cached_property
class Circle:
    r = 2
    @cached_property
    def area(self):
        print("computing")
        return 3 * self.r ** 2
c = Circle()
print(c.area)
print(c.area)""",
            output="computing\n12\n12",
            point="Use cached_property for a slow value that never changes.",
        ),
        Slide(
            title="wraps keeps the original name",
            text="A decorator's inner function would replace the name and docs of the function it wraps. @wraps(f) copies them across, so the decorated function still looks like itself.",
            code=r"""from functools import wraps
def loud(f):
    @wraps(f)
    def inner(n):
        return f(n).upper()
    return inner
@loud
def hi(n):
    return "hi " + n
print(hi("bo"), hi.__name__)""",
            output="HI BO hi",
            point="Always put @wraps(f) on the inner function of a decorator.",
        ),
        Slide(
            title="total_ordering fills in comparisons",
            text="Define __eq__ and just one of <, <=, > or >=. The total_ordering decorator writes the other comparison methods for you.",
            code=r"""from functools import total_ordering
@total_ordering
class Ver:
    def __init__(self, n):
        self.n = n
    def __eq__(self, o):
        return self.n == o.n
    def __lt__(self, o):
        return self.n < o.n
print(Ver(1) <= Ver(2), Ver(3) > Ver(2), Ver(2) >= Ver(2))""",
            output="True True True",
            point="Write __eq__ and __lt__; total_ordering does the other four.",
        ),
        Slide(
            title="singledispatch: choose by type",
            text="A singledispatch function picks which version to run from the type of its first argument. The plain function is the fallback; register adds a version for another type.",
            code=r"""from functools import singledispatch
@singledispatch
def show(x):
    return "other"
show.register(int, lambda x: "int")
show.register(str, lambda x: "str")
print(show(1), show("a"), show(2.5))""",
            output="int str other",
            point="singledispatch replaces a long if/elif chain of isinstance checks.",
        ),
        Slide(
            title="cmp_to_key: old-style comparisons",
            text="sorted wants a key function, but sometimes you have a compare function that returns negative, zero or positive. cmp_to_key turns it into a key.",
            code=r"""from functools import cmp_to_key
def by_len_then_alpha(a, b):
    if len(a) != len(b):
        return len(a) - len(b)
    return (a > b) - (a < b)
words = ["pear", "fig", "apple", "kiwi", "plum"]
print(sorted(words, key=cmp_to_key(by_len_then_alpha)))""",
            output="['fig', 'kiwi', 'pear', 'plum', 'apple']",
            point="Prefer a plain key= function; use cmp_to_key only when you already have a compare function.",
        ),
        Slide(
            title="partialmethod: partial for methods",
            text="partial does not work well inside a class body, because the first argument must be self. partialmethod builds methods that call another method with fixed arguments.",
            code=r"""from functools import partialmethod
class Cell:
    on = False
    def set(self, on):
        self.on = on
    enable = partialmethod(set, True)
    disable = partialmethod(set, False)
c = Cell()
c.enable()
print(c.on)""",
            output="True",
            point="partialmethod makes enable() and disable() out of one set(value) method.",
        ),
        Slide(
            title="reduce versus a plain loop",
            text="reduce and a loop compute the same thing here: build a number from its digits. A loop is often easier to read, so use reduce when the fold is short and obvious.",
            code=r"""from functools import reduce
nums = [3, 1, 4, 1, 5]
total = 0
for n in nums:
    total = total * 10 + n
print(total)
print(reduce(lambda acc, n: acc * 10 + n, nums, 0))""",
            output="31415\n31415",
            point="A reduce is a loop with an accumulator; pick whichever reads clearer.",
        ),
        Slide(
            title="Composing functions with reduce",
            text="reduce can chain functions: each step wraps the result so far in the next function. The pipeline then runs them left to right.",
            code=r"""from functools import reduce
def compose(*fs):
    return reduce(lambda f, g: lambda x: g(f(x)), fs)
add1 = lambda x: x + 1
dbl = lambda x: x * 2
pipeline = compose(add1, dbl, str)
print(pipeline(4))
print(repr(pipeline(4)))""",
            output="10\n'10'",
            point="compose(f, g, h)(x) means h(g(f(x))).",
        ),
        Slide(
            title="A memoized function's call count",
            text="Naive Fibonacci recomputes the same values again and again. With a cache each n runs exactly once, so fib(20) makes only 21 real calls.",
            code=r"""from functools import lru_cache
calls = 0
@lru_cache(maxsize=None)
def fib(n):
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)
print(fib(20), calls)""",
            output="6765 21",
            point="Caching turns an exponential recursion into one call per distinct input.",
        ),
        Slide(
            title="Cached arguments must be hashable",
            text="A cache stores answers in a dict keyed by the arguments, so the arguments must be hashable. A list is not, so passing one raises TypeError; a tuple works.",
            code=r"""from functools import cache
@cache
def total(xs):
    return sum(xs)
print(total((1, 2, 3)))
try:
    total([1, 2, 3])
except TypeError as e:
    print(type(e).__name__)""",
            output="6\nTypeError",
            point="Pass tuples, not lists, to a cached function.",
        ),
    ),
)
