"""Bit Manipulation: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 128

DECK = Deck(
    id="py-bits",
    title="Bit Manipulation",
    language="python",
    blurb="Binary, the bit operators, masks and the small tricks (n & (n - 1), xor) that interview problems love.",
    slides=(
        Slide(
            title="Binary with bin() and format()",
            text="Every int is stored as bits. bin() shows them with a 0b prefix, format(n, '08b') pads to 8 digits, and int(text, 2) reads binary back.",
            code=r"""n = 10
print(bin(n))
print(format(n, "08b"))
print(int("1010", 2))
print(0b1010 + 1)""",
            output="0b1010\n00001010\n10\n11",
            point="bin() shows the bits; int(text, 2) turns bits back into a number.",
        ),
        Slide(
            title="The operators: & | ^",
            text="Work on two numbers bit by bit. & keeps a bit only if both have it, | keeps it if either has it, ^ keeps it if exactly one has it.",
            code=r"""a = 12   # 1100
b = 10   # 1010
print(a & b, a | b, a ^ b)
print(bin(a & b), bin(a ^ b))""",
            output="8 14 6\n0b1000 0b110",
            point="AND = both, OR = either, XOR = exactly one.",
        ),
        Slide(
            title="Check a bit",
            text="To look at bit i, shift the number right i places and AND with 1. Bit 0 is the rightmost one.",
            code=r"""n = 10   # 1010
for i in range(4):
    print(i, (n >> i) & 1)""",
            output="0 0\n1 1\n2 0\n3 1",
            point="(n >> i) & 1 is bit i of n.",
        ),
        Slide(
            title="Set, clear and toggle a bit",
            text="Build a mask with 1 << i. OR with it sets the bit, AND with its inverse clears the bit, and XOR flips it.",
            code=r"""n = 0b1010
print(bin(n | 1 << 2))
print(bin(n & ~(1 << 1)))
print(bin(n ^ 1 << 3))""",
            output="0b1110\n0b1000\n0b10",
            point="Set with |, clear with & ~, toggle with ^.",
        ),
        Slide(
            title="n & (n - 1) clears the lowest 1",
            text="Subtracting 1 flips the lowest 1 bit and every 0 below it. ANDing with the original therefore wipes out exactly that lowest 1.",
            code=r"""n = 0b101100
print(bin(n))
print(bin(n & (n - 1)))
print(bin(n & (n - 1) & (n - 1 - 1)))""",
            output="0b101100\n0b101000\n0b101000",
            point="n & (n - 1) removes the lowest set bit.",
        ),
        Slide(
            title="Counting the set bits",
            text="Python 3.10+ has int.bit_count(). The classic loop (Kernighan) removes the lowest 1 each turn, so it runs once per set bit.",
            code=r"""print((13).bit_count())
n, c = 13, 0
while n:
    n &= n - 1
    c += 1
print(c)
print(bin(13).count("1"))""",
            output="3\n3\n3",
            point="Count bits with bit_count(), or loop n &= n - 1.",
        ),
        Slide(
            title="Is it a power of two?",
            text="A power of two has exactly one 1 bit, so n & (n - 1) is 0. Check n > 0 too, because zero is not a power of two.",
            code=r"""def is_pow2(n):
    return n > 0 and (n & (n - 1)) == 0

print([is_pow2(x) for x in (0, 1, 6, 8, 64)])""",
            output="[False, True, False, True, True]",
            point="n > 0 and n & (n - 1) == 0, with the brackets.",
        ),
        Slide(
            title="x ^ x == 0: the single number",
            text="XOR of a number with itself is 0, and XOR with 0 changes nothing. XOR a whole list and every pair cancels, leaving the one that has no partner.",
            code=r"""print(5 ^ 5, 5 ^ 0)
r = 0
for x in [4, 1, 2, 1, 2]:
    r ^= x
print(r)""",
            output="0 5\n4",
            point="Pairs cancel under XOR, so the loner survives.",
        ),
        Slide(
            title="Swapping with xor",
            text="Three XORs swap two ints without a temporary. It is a classic puzzle; in real Python a, b = b, a is clearer.",
            code=r"""a, b = 5, 9
a ^= b
b ^= a
a ^= b
print(a, b)
a, b = b, a
print(a, b)""",
            output="9 5\n5 9",
            point="XOR swap works, but tuple swap is what you write.",
        ),
        Slide(
            title="Masks: every subset of 3 items",
            text="With 3 items there are 2**3 = 8 masks from 0 to 7. Bit i of the mask says whether item i is in the subset.",
            code=r"""items = ["a", "b", "c"]
for mask in range(8):
    print(mask, [items[i] for i in range(3) if mask >> i & 1])""",
            output="0 []\n1 ['a']\n2 ['b']\n3 ['a', 'b']\n4 ['c']\n5 ['a', 'c']\n6 ['b', 'c']\n7 ['a', 'b', 'c']",
            point="range(2 ** n) walks every subset of n items.",
        ),
        Slide(
            title="Lowest set bit: n & -n",
            text="Negative numbers are stored as the inverse plus one, so -n keeps the lowest 1 and flips everything above it. ANDing leaves only that lowest 1.",
            code=r"""for n in (12, 10, 8, 7):
    print(n, n & -n)""",
            output="12 4\n10 2\n8 8\n7 1",
            point="n & -n isolates the lowest set bit.",
        ),
        Slide(
            title="~x == -x - 1 in Python",
            text="Python ints have no fixed width, so ~x flips an endless run of bits and the answer is always -x - 1. To get a fixed-width view, AND with a mask.",
            code=r"""print(~5, ~0, ~-1)
print(~5 == -5 - 1)
print(~5 & 0xF)""",
            output="-6 -1 0\nTrue\n10",
            point="~x is -x - 1; use & 0xFF (or similar) for fixed width.",
        ),
        Slide(
            title="Shifts multiply and divide by 2",
            text="n << k is n times 2**k, and n >> k is n // 2**k, rounding down. That includes negative numbers, which round toward minus infinity.",
            code=r"""print(5 << 1, 5 << 3)
print(40 >> 3)
print(-7 >> 1, -7 // 2)""",
            output="10 40\n5\n-4 -4",
            point="<< k multiplies by 2**k, >> k floor-divides by 2**k.",
        ),
        Slide(
            title="Gray code",
            text="In Gray code, neighbouring numbers differ by exactly one bit. The formula is n ^ (n >> 1).",
            code=r"""print(" ".join(format(i ^ (i >> 1), "03b") for i in range(8)))""",
            output="000 001 011 010 110 111 101 100",
            point="n ^ (n >> 1) turns a counter into Gray code.",
        ),
        Slide(
            title="Packing flags into one int",
            text="Give each flag its own bit. One int then holds the whole set: OR adds a flag, AND tests one, AND with the inverse removes one.",
            code=r"""READ, WRITE, EXEC = 1, 2, 4
perm = READ | EXEC
print(perm)
print(bool(perm & WRITE))
perm |= WRITE
print(perm)
perm &= ~READ
print(perm)""",
            output="5\nFalse\n7\n6",
            point="One bit per flag: | adds, & tests, & ~ removes.",
        ),
    ),
)
