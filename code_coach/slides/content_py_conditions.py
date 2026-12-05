"""Conditions and Booleans: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 24

DECK = Deck(
    id="py-conditions",
    title="Conditions and Booleans",
    language="python",
    blurb="Chained comparisons, and/or/not, short-circuiting, truthiness, guard clauses, any and all, and De Morgan.",
    slides=(
        Slide(
            title="Comparisons and chaining",
            text="Python lets you chain comparisons the way you write them in maths: 0 < x < 10 means x is between 0 and 10. Different number types compare by value.",
            code=r"""print(1 < 2 < 3)
print(1 < 3 < 2)
print(5 == 5.0)
x = 7
print(0 < x < 10)""",
            output="True\nFalse\nTrue\nTrue",
            point="a < b < c checks both comparisons at once.",
        ),
        Slide(
            title="Precedence: not, and, or",
            text="not binds tightest, then and, then or. So 'True or False and False' is True, because the and is done first. Use brackets whenever it is not obvious.",
            code=r"""print(not True or True)
print(True or False and False)
print((True or False) and False)
print(not (1 == 2))""",
            output="True\nTrue\nFalse\nTrue",
            point="not, then and, then or. Add brackets to be clear.",
        ),
        Slide(
            title="Short-circuiting",
            text="and and or stop as soon as the answer is known. The right side is never even evaluated if the left side already decides it.",
            code=r"""def boom():
    print("called")
    return True
print(False and boom())
print(True or boom())
print(True and boom())""",
            output="False\nTrue\ncalled\nTrue",
            point="The right side only runs when the left side cannot decide.",
        ),
        Slide(
            title="Truthiness of every type",
            text="Zero, empty containers, empty text and None count as False. Nearly everything else counts as True, including the text '0' and a list that holds a zero.",
            code=r"""vals = (0, 0.0, "", [], {}, set(), (), None,
        "0", [0], 0.1, " ")
print([bool(v) for v in vals])""",
            output="[False, False, False, False, False, False, False, False, True, True, True, True]",
            point="Empty or zero is False. Anything with something in it is True.",
        ),
        Slide(
            title="is None vs == None",
            text="== can be redefined by a class, so it may lie. 'is' asks whether it is the one and only None object, and cannot be fooled. Always write is None.",
            code=r"""class Weird:
    def __eq__(self, other):
        return True
w = Weird()
print(w == None)
print(w is None)
x = None
print(x is None)""",
            output="True\nFalse\nTrue",
            point="Test for None with 'is None', never '== None'.",
        ),
        Slide(
            title="in for membership",
            text="'in' asks whether a value is inside a list, tuple, string, set or dict. For a dict it checks the keys. 'not in' is the opposite.",
            code=r"""print(3 in [1, 2, 3])
print("ell" in "hello")
print("a" in {"a": 1})
print(1 in {"a": 1})
print(4 not in (1, 2))""",
            output="True\nTrue\nTrue\nFalse\nTrue",
            point="'in' on a dict looks at keys, on a string at substrings.",
        ),
        Slide(
            title="Conditional expressions",
            text="'A if test else B' is an if/else that produces a value, so it fits inside an assignment, a call or a comprehension.",
            code=r"""age = 20
label = "adult" if age >= 18 else "minor"
print(label)
print("even" if 7 % 2 == 0 else "odd")
print([("big" if n > 2 else "small") for n in (1, 3)])""",
            output="adult\nodd\n['small', 'big']",
            point="value_if_true if test else value_if_false",
        ),
        Slide(
            title="Nested ifs vs one condition",
            text="Two ifs stacked inside each other, with nothing else in between, do the same job as one if with 'and'. The flat version is easier to read.",
            code=r"""x, y = 5, 8
if x > 0:
    if y > 0:
        print("nested")
if x > 0 and y > 0:
    print("combined")""",
            output="nested\ncombined",
            point="Combine conditions with 'and' instead of nesting when you can.",
        ),
        Slide(
            title="Guard clauses",
            text="Handle the bad or special cases first and return early. The main path then stays flat instead of sinking deeper into else blocks.",
            code=r"""def grade(score):
    if score < 0 or score > 100:
        return "invalid"
    if score >= 50:
        return "pass"
    return "fail"
print(grade(-5), grade(70), grade(20))""",
            output="invalid pass fail",
            point="Check the exits first; keep the normal path unindented.",
        ),
        Slide(
            title="any() and all() on empty input",
            text="any is True if at least one item is true; all is True if none are false. With nothing to look at, any has found nothing (False) and all has found no counterexample (True).",
            code=r"""print(any([]))
print(all([]))
print(any([0, "", None]))
print(all([1, "a", [0]]))""",
            output="False\nTrue\nFalse\nTrue",
            point="any([]) is False, but all([]) is True.",
        ),
        Slide(
            title="Comparing different types",
            text="Equality between unrelated types is simply False. But ordering them with < is not allowed and raises a TypeError. Ints and floats are fine together.",
            code=r"""print(1 == "1")
try:
    1 < "2"
except TypeError as e:
    print(type(e).__name__)
print(1 < 2.5)
print(None == 0)""",
            output="False\nTypeError\nTrue\nFalse",
            point="== across types is False; < across types is an error.",
        ),
        Slide(
            title="Tuples compare in order",
            text="Tuples, lists and strings compare item by item from the left, and the first difference decides. If one is a prefix of the other, the shorter is smaller.",
            code=r"""print((1, 2) < (1, 3))
print((2, 0) < (1, 99))
print((1, 2) < (1, 2, 0))
print("apple" < "banana", [1, 2] < [1, 10])""",
            output="True\nFalse\nTrue\nTrue True",
            point="Lexicographic: the first position that differs decides.",
        ),
        Slide(
            title="bool is an int",
            text="True is 1 and False is 0, because bool is a kind of int. So you can add them, count with them, and even use them as list positions.",
            code=r"""print(True + True)
print(True == 1, False == 0)
print(isinstance(True, int))
print(sum([True, False, True, True]))
print(["a", "b"][True])""",
            output="2\nTrue True\nTrue\n3\nb",
            point="sum of a list of booleans counts the Trues.",
        ),
        Slide(
            title="De Morgan's laws",
            text="'not (a and b)' equals '(not a) or (not b)'. And 'not (a or b)' equals '(not a) and (not b)'. The table below shows the first law holds for every input.",
            code=r"""for a in (True, False):
    for b in (True, False):
        left = not (a and b)
        right = (not a) or (not b)
        print(a, b, left == right)""",
            output="True True True\nTrue False True\nFalse True True\nFalse False True",
            point="Pushing a not inside swaps and with or.",
        ),
        Slide(
            title="Return the condition itself",
            text="A comparison already is a bool, so there is no need for 'if cond: return True else: return False'. Just return the comparison.",
            code=r"""def is_even(n):
    return n % 2 == 0
print(is_even(4), is_even(5))
ok = 3 > 2
print(ok, type(ok).__name__)""",
            output="True False\nTrue bool",
            point="return n % 2 == 0 beats an if/else that returns True/False.",
        ),
    ),
)
