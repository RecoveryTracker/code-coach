"""Math Problems: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 134

DECK = Deck(
    id="py-math-problems",
    title="Math Problems",
    language="python",
    blurb="Primes, gcd, fast powers, modular arithmetic, digits and the number tricks interviews keep asking.",
    slides=(
        Slide(
            title="Sieve of Eratosthenes",
            text="Mark everything as prime, then for each prime p cross out its multiples starting at p * p. Anything left standing is prime. You only need p up to the square root of n.",
            code=r"""n = 30
is_p = [True] * (n + 1); is_p[0] = is_p[1] = False
for i in range(2, int(n ** 0.5) + 1):
    if is_p[i]:
        for j in range(i * i, n + 1, i): is_p[j] = False
print([i for i, p in enumerate(is_p) if p])""",
            output="[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]",
            point="Cross out multiples from p * p: about O(n log log n).",
        ),
        Slide(
            title="Prime factorisation",
            text="Divide out each divisor d as many times as it fits, trying d = 2, 3, 4... while d * d <= n. Whatever is left above 1 is itself a prime.",
            code=r"""def factors(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0: out.append(d); n //= d
        d += 1
    return out + ([n] if n > 1 else [])
print(factors(360), factors(97))""",
            output="[2, 2, 2, 3, 3, 5] [97]",
            point="Trial division up to the square root is enough.",
        ),
        Slide(
            title="gcd by Euclid, and lcm",
            text="The gcd of a and b is the gcd of b and a % b; stop when the remainder is 0. The lcm then follows from a * b // gcd.",
            code=r"""def gcd(a, b):
    while b: a, b = b, a % b
    return a
print(gcd(48, 18), 48 * 18 // gcd(48, 18))
print(gcd(17, 5))""",
            output="6 144\n1",
            point="gcd(a, b) = gcd(b, a % b); lcm = a * b // gcd.",
        ),
        Slide(
            title="Fast exponentiation",
            text="To compute a ** b, look at the bits of b. Square a at every step and multiply it into the result when the current bit is 1. That takes about log2(b) steps. pow(a, b, m) does it with a modulus.",
            code=r"""def power(a, b):
    r = 1
    while b:
        if b & 1: r *= a
        a *= a; b >>= 1
    return r
print(power(3, 13), pow(3, 13, 1000))""",
            output="1594323 323",
            point="Square and halve: O(log b) multiplications.",
        ),
        Slide(
            title="Counting modulo 10**9 + 7",
            text="Big counts are asked 'modulo 10**9 + 7' so they fit. You may take the remainder after every add or multiply. Python's % is never negative, and pow(x, -1, p) gives the modular inverse.",
            code=r"""MOD = 10**9 + 7
a = b = 10**9
print(a * b % MOD)
print((a + b) % MOD)
print((3 - 5) % MOD)
print(pow(2, -1, MOD))""",
            output="49\n999999993\n1000000005\n500000004",
            point="Reduce after each step; % keeps results in 0..MOD-1.",
        ),
        Slide(
            title="Counting digits",
            text="Three ways: the length of the string, a loop that divides by 10 until nothing is left, or log10 plus one for positive numbers.",
            code=r"""from math import log10
n = 12345
print(len(str(n)), int(log10(n)) + 1)
c = 0
while n: n //= 10; c += 1
print(c)""",
            output="5 5\n5",
            point="Dividing by 10 drops one digit at a time.",
        ),
        Slide(
            title="Reversing an integer",
            text="Peel off the last digit with % 10 and push it onto the result with * 10. Handle the sign separately. Trailing zeros vanish.",
            code=r"""def rev(n):
    sign, n, r = (-1 if n < 0 else 1), abs(n), 0
    while n: r = r * 10 + n % 10; n //= 10
    return sign * r
print(rev(123), rev(-450), rev(1200))""",
            output="321 -54 21",
            point="n % 10 pops a digit; r * 10 + d pushes it.",
        ),
        Slide(
            title="Palindrome number without strings",
            text="Reverse only the second half of the digits. When the reversed half catches up with what is left, compare them; an odd digit count leaves one extra digit in the half, so drop it with // 10.",
            code=r"""def is_pal(n):
    if n < 0 or (n % 10 == 0 and n != 0): return False
    half = 0
    while n > half: half = half * 10 + n % 10; n //= 10
    return n == half or n == half // 10
print(is_pal(121), is_pal(1221), is_pal(10), is_pal(-121))""",
            output="True True False False",
            point="Reverse half the number, not all of it.",
        ),
        Slide(
            title="Digit sum until one digit",
            text="Add the digits again and again until a single digit remains. There is a shortcut: for positive n the answer is 1 + (n - 1) % 9, because a number and its digit sum have the same remainder mod 9.",
            code=r"""n = 9875
while n > 9: n = sum(int(d) for d in str(n))
print(n)
print(1 + (9875 - 1) % 9)""",
            output="2\n2",
            point="Digital root = 1 + (n - 1) % 9 for n > 0.",
        ),
        Slide(
            title="Happy number: cycle detection",
            text="Replace n by the sum of the squares of its digits, over and over. If it reaches 1 it is happy; if a value repeats, it is stuck in a loop. A set of seen values spots the repeat.",
            code=r"""def happy(n):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n); n = sum(int(d) ** 2 for d in str(n))
    return n == 1
print(happy(19), happy(2))""",
            output="True False",
            point="A repeated value means a cycle; stop.",
        ),
        Slide(
            title="A row of Pascal's triangle",
            text="Each row is the row above added to itself shifted by one. Pad with a 0 on the left and on the right and add the two lists pairwise.",
            code=r"""row = [1]
for _ in range(4):
    print(row)
    row = [a + b for a, b in zip([0] + row, row + [0])]
print(row)""",
            output="[1]\n[1, 1]\n[1, 2, 1]\n[1, 3, 3, 1]\n[1, 4, 6, 4, 1]",
            point="New row = old row + old row shifted by one.",
        ),
        Slide(
            title="nCr with math.comb",
            text="math.comb(n, r) counts ways to choose r items from n. It is 0 when r is bigger than n. It also counts grid paths: moving right and down needs a choice of which steps go down.",
            code=r"""from math import comb
print(comb(5, 2), comb(10, 3), comb(3, 5))
print(comb(5, 2) == comb(5, 3))
print(comb(2 + 2, 2))  # paths across a 3 by 3 grid""",
            output="10 120 0\nTrue\n6",
            point="comb(n, r) == comb(n, n - r).",
        ),
        Slide(
            title="Fibonacci in O(n), O(1) space",
            text="Keep only the last two values. Each step moves the pair forward: the new b is a + b, the new a is the old b. No list, no recursion.",
            code=r"""def fib(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    return a
print([fib(i) for i in range(10)], fib(50))""",
            output="[0, 1, 1, 2, 3, 5, 8, 13, 21, 34] 12586269025",
            point="Two variables are all the memory you need.",
        ),
        Slide(
            title="Perfect squares with isqrt",
            text="math.isqrt(n) is the exact integer square root, with no float rounding trouble. A number is a perfect square when isqrt(n) squared gives n back.",
            code=r"""from math import isqrt
def is_square(n): return isqrt(n) ** 2 == n
print(isqrt(17), is_square(16), is_square(17), isqrt(10**18))""",
            output="4 True False 1000000000",
            point="Prefer isqrt to n ** 0.5 for exact answers.",
        ),
        Slide(
            title="Excel column title to number",
            text="Column names are like a base-26 number with digits A=1 to Z=26 (no zero). Read left to right: multiply the total by 26 and add the letter's value.",
            code=r"""def col(s):
    n = 0
    for ch in s: n = n * 26 + ord(ch) - 64
    return n
print(col("A"), col("Z"), col("AA"), col("ZY"))""",
            output="1 26 27 701",
            point="Base 26 with digits 1..26: n * 26 + value.",
        ),
    ),
)
