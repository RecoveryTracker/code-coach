"""statistics, Random and Math Recipes: a passive deck. Every `output` was worked out by hand
(seeded random values are fixed by the seed and were checked run to run) and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 109

DECK = Deck(
    id="py-stats-random",
    title="statistics, Random and Math Recipes",
    language="python",
    blurb="Averages, spread, seeded random numbers and small math helpers that save you writing loops.",
    slides=(
        Slide(
            title="statistics: mean, median, mode",
            text="mean is the sum divided by the count. median is the middle value once sorted. mode is the most common value.",
            code=r"""import statistics
data = [2, 4, 4, 6, 9]
print(statistics.mean(data))
print(statistics.median(data))
print(statistics.mode(data))""",
            output="5\n4\n4",
            point="Use mean for the typical value, median when a few huge values would distort it.",
        ),
        Slide(
            title="median_low and median_high",
            text="With an even count the median falls between two values, so it is their average and becomes a float. median_low and median_high pick one of the two real values instead.",
            code=r"""import statistics
data = [1, 3, 5, 7]
print(statistics.median(data))
print(statistics.median_low(data))
print(statistics.median_high(data))""",
            output="4.0\n3\n5",
            point="median_low and median_high always return a value that is really in the data.",
        ),
        Slide(
            title="mode versus multimode",
            text="When values tie for most common, mode returns the first one it met (Python 3.8+). multimode returns every tied value, as a list.",
            code=r"""import statistics
data = [1, 1, 2, 2, 3]
print(statistics.mode(data))
print(statistics.multimode(data))
print(statistics.multimode([5]))""",
            output="1\n[1, 2]\n[5]",
            point="multimode is the safe choice when ties matter.",
        ),
        Slide(
            title="stdev versus pstdev",
            text="Standard deviation measures how spread out numbers are. pstdev treats the data as the whole population; stdev treats it as a sample, divides by one less, and so comes out a little larger.",
            code=r"""import statistics
data = [2, 4, 4, 4, 5, 5, 7, 9]
print(statistics.pstdev(data))
print(round(statistics.stdev(data), 3))""",
            output="2.0\n2.138",
            point="Round float results before printing so the text is stable.",
        ),
        Slide(
            title="quantiles: cut points",
            text="quantiles splits sorted data into equal-sized groups and returns the cut points. The default n=4 gives three cut points: the quartiles.",
            code=r"""import statistics
data = [1, 2, 3, 4, 5, 6, 7, 8, 9]
print(statistics.quantiles(data))
print(statistics.quantiles(data, n=2))""",
            output="[2.5, 5.0, 7.5]\n[5.0]",
            point="n=4 gives quartiles, n=10 gives deciles, n=100 gives percentiles.",
        ),
        Slide(
            title="random.seed makes it repeatable",
            text="Random numbers come from a formula that starts at a seed. The same seed always gives the same sequence, so the values below are fixed by seed 42.",
            code=r"""import random
random.seed(42)
print(random.random())
print(random.randint(1, 6))
print(random.randint(1, 6))""",
            output="0.6394267984578837\n1\n6",
            point="Seed a generator when you need a repeatable test or a replayable game.",
        ),
        Slide(
            title="random.Random(seed): your own generator",
            text="random.Random(7) is a separate generator with its own state. Two of them with the same seed stay in step, and neither disturbs the global random module.",
            code=r"""import random
a = random.Random(7)
b = random.Random(7)
print(a.random() == b.random())
print(a.randint(1, 100), b.randint(1, 100))""",
            output="True\n20 20",
            point="Pass a Random instance around instead of relying on global state.",
        ),
        Slide(
            title="choice, sample and shuffle",
            text="choice picks one item, sample picks several without repeats, and shuffle reorders a list in place. With the seed set first, the picks below are fixed.",
            code=r"""import random
random.seed(1)
print(random.choice(["red", "green", "blue"]))
print(random.sample(range(10), 3))
xs = [1, 2, 3, 4, 5]
random.seed(3)
random.shuffle(xs)
print(xs)""",
            output="red\n[9, 1, 4]\n[1, 3, 4, 5, 2]",
            point="shuffle changes the list itself and returns None.",
        ),
        Slide(
            title="randint includes both ends",
            text="random.randint(1, 3) can return 1, 2 or 3: unlike range, the top number is included. After many draws all three appear.",
            code=r"""import random
random.seed(5)
rolls = [random.randint(1, 3) for _ in range(20)]
print(sorted(set(rolls)))
print(min(rolls), max(rolls))""",
            output="[1, 2, 3]\n1 3",
            point="randint(a, b) is inclusive; randrange(a, b) stops before b.",
        ),
        Slide(
            title="math.fsum versus adding in a loop",
            text="Adding floats one at a time with + collects tiny rounding errors. fsum tracks the lost bits and returns the correctly rounded total. (Since 3.12 the built-in sum is also compensated, so it matches fsum here.)",
            code=r"""import math
vals = [0.1] * 10
total = 0.0
for v in vals:
    total += v
print(total)
print(math.fsum(vals))""",
            output="0.9999999999999999\n1.0",
            point="Use math.fsum when many small floats must add up cleanly.",
        ),
        Slide(
            title="math.prod and math.isqrt",
            text="prod multiplies everything in an iterable, and an empty one gives 1. isqrt is the integer square root: the whole number below the real root, with no float error.",
            code=r"""import math
print(math.prod([1, 2, 3, 4]))
print(math.prod([]))
print(math.isqrt(17))
print(math.isqrt(10 ** 20))""",
            output="24\n1\n4\n10000000000",
            point="isqrt is exact even for huge integers where math.sqrt would round.",
        ),
        Slide(
            title="math.dist: distance between points",
            text="math.dist takes two points as sequences of coordinates and returns the straight-line distance. It works in any number of dimensions.",
            code=r"""import math
print(math.dist((0, 0), (3, 4)))
print(math.dist((1, 1), (4, 5)))
print(math.dist((0, 0, 0), (2, 3, 6)))""",
            output="5.0\n5.0\n7.0",
            point="dist replaces a hand-written sqrt of squared differences.",
        ),
        Slide(
            title="math.copysign: borrow a sign",
            text="copysign(x, y) returns the size of x with the sign of y. It even sees the sign of negative zero, which comparing with < cannot.",
            code=r"""import math
print(math.copysign(3, -1))
print(math.copysign(-2, 5))
print(math.copysign(1, -0.0))
print(-0.0 < 0)""",
            output="-3.0\n2.0\n-1.0\nFalse",
            point="copysign always returns a float.",
        ),
        Slide(
            title="Round to a multiple",
            text="To round to the nearest 5 or 100, divide, round, then multiply back. Floor division instead of round gives the multiple at or below.",
            code=r"""def round_to(x, m):
    return round(x / m) * m
print(round_to(37, 5))
print(round_to(38, 5))
print(round_to(1234, 100))
print(37 // 5 * 5)""",
            output="35\n40\n1200\n35",
            point="round(x / m) * m rounds to the nearest multiple of m.",
        ),
        Slide(
            title="Clamp a value into a range",
            text="Python has no built-in clamp, but min and max together pin a value between a low and a high limit.",
            code=r"""def clamp(x, lo, hi):
    return max(lo, min(x, hi))
print(clamp(15, 0, 10))
print(clamp(-3, 0, 10))
print(clamp(7, 0, 10))""",
            output="10\n0\n7",
            point="max(lo, min(x, hi)): too high is cut to hi, too low is lifted to lo.",
        ),
    ),
)
