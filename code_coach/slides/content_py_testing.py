"""Testing and Debugging: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 97

DECK = Deck(
    id="py-testing",
    title="Testing and Debugging",
    language="python",
    blurb="assert, small tests, unittest, doctest, edge cases, print debugging, logging and ways to hunt a bug.",
    slides=(
        Slide(
            title="assert with a message",
            text="assert checks that something is true and raises AssertionError if not. The text after the comma is the message, so a failure explains itself.",
            code=r"""def avg(xs):
    assert xs, "avg needs at least one number"
    return sum(xs) / len(xs)
try:
    avg([])
except AssertionError as e:
    print("failed:", e)""",
            output="failed: avg needs at least one number",
            point="Use assert for things that must be true, not for checking user input.",
        ),
        Slide(
            title="A small test function",
            text="A test is just a function that asserts what should be true. If it returns quietly, everything held; if an assert fails, you see exactly which one.",
            code=r"""def add(a, b):
    return a + b
def test_add():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
test_add()
print("ok")""",
            output="ok",
            point="No framework needed to start: call the test and see if it complains.",
        ),
        Slide(
            title="unittest.TestCase and a runner",
            text="A TestCase class holds methods that start with test. A runner runs them and returns a result object. Here the runner's own text goes to a StringIO, and we print only the counts.",
            code=r"""import io, unittest
class T(unittest.TestCase):
    def test_a(self):
        self.assertEqual(1 + 1, 2)
    def test_b(self):
        self.assertEqual(2 * 2, 5)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(T)
result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
print(result.wasSuccessful(), len(result.failures), result.testsRun)""",
            output="False 1 2",
            point="The result tells you how many tests ran and how many failed.",
        ),
        Slide(
            title="assertEqual and assertRaises",
            text="assertEqual compares two values and shows both when they differ. assertRaises passes only if the code inside its with block raises that error.",
            code=r"""import io, unittest
class T(unittest.TestCase):
    def test_raises(self):
        with self.assertRaises(ZeroDivisionError):
            1 / 0
    def test_eq(self):
        self.assertEqual("ab".upper(), "AB")
suite = unittest.defaultTestLoader.loadTestsFromTestCase(T)
r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
print(r.wasSuccessful(), r.testsRun)""",
            output="True 2",
            point="Test that bad input raises the right error, not only that good input works.",
        ),
        Slide(
            title="setUp gives each test a fresh start",
            text="setUp runs before every test method. Changes one test makes to self.items are gone by the time the next test starts.",
            code=r"""import io, unittest
class T(unittest.TestCase):
    def setUp(self): self.items = [1, 2, 3]
    def test_len(self):
        self.items.append(4)
        self.assertEqual(len(self.items), 4)
    def test_fresh(self):
        self.assertEqual(len(self.items), 3)
r = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.defaultTestLoader.loadTestsFromTestCase(T))
print(r.wasSuccessful(), r.testsRun)""",
            output="True 2",
            point="Tests should not depend on each other or on running order.",
        ),
        Slide(
            title="doctest: examples that check themselves",
            text="A docstring can hold lines starting with >>> and the expected output beneath. doctest runs them and counts the ones that do not match. This docstring is wrong on purpose.",
            code=r'''import doctest, io, contextlib
def double(n):
    """
    >>> double(5)
    11
    """
    return n * 2
with contextlib.redirect_stdout(io.StringIO()):
    r = doctest.testmod()
print(r.failed, r.attempted)''',
            output="1 1",
            point="doctest keeps the examples in your documentation honest.",
        ),
        Slide(
            title="Test the edges",
            text="Bugs hide at the edges: empty input, one item, negatives, ties. Try those on purpose, not just the happy case.",
            code=r"""def biggest(xs):
    return max(xs) if xs else None
print(biggest([]))
print(biggest([7]))
print(biggest([-5, -2, -9]))
print(biggest([3, 3]))""",
            output="None\n7\n-2\n3",
            point="Ask what happens with nothing, one thing, and the strangest valid thing.",
        ),
        Slide(
            title="Test the failure path too",
            text="A function that rejects bad input is behaviour worth testing. Loop over bad inputs and check each is refused with the error you expect.",
            code=r"""def parse_age(s):
    n = int(s)
    if n < 0:
        raise ValueError("negative")
    return n
for bad in ["-1", "x"]:
    try:
        parse_age(bad)
    except ValueError as e:
        print("ok:", e)""",
            output="ok: negative\nok: invalid literal for int() with base 10: 'x'",
            point="A test that expects an error should fail if no error comes.",
        ),
        Slide(
            title="Print debugging with f\"{x=}\"",
            text="Put an equals sign after a name inside an f-string and it prints the name and its value. It works on whole expressions too.",
            code=r"""x = 7
items = [1, 2]
print(f"{x=}")
print(f"{len(items)=}")
print(f"{x * 2 = }")""",
            output="x=7\nlen(items)=2\nx * 2 = 14",
            point="f\"{value=}\" saves typing the name twice.",
        ),
        Slide(
            title="repr() shows hidden whitespace",
            text="print hides trailing spaces, tabs and newlines. repr shows them as they really are, which explains many 'why are these not equal' mysteries.",
            code=r"""name = "ann \t"
print(name == "ann")
print(repr(name))
print(name.strip() == "ann")""",
            output="False\n'ann \\t'\nTrue",
            point="When two strings look the same but differ, print repr() of both.",
        ),
        Slide(
            title="breakpoint() and pdb (described)",
            text="Writing breakpoint() in your code pauses the program there and opens pdb, the built-in debugger. You can print variables, type n for the next line, s to step into a call, c to continue and q to quit. It waits for you, so it never belongs in this slide's code.",
            point="breakpoint() stops the program right where the bug is, so you can look around.",
        ),
        Slide(
            title="Logging levels",
            text="logging has levels: DEBUG, INFO, WARNING, ERROR, CRITICAL. A level setting hides everything below it. Here the output goes to a StringIO with a fixed format.",
            code=r"""import io, logging
buf = io.StringIO()
logging.basicConfig(stream=buf, format="%(levelname)s:%(message)s", level=logging.INFO)
logging.debug("hidden")
logging.info("shown")
logging.warning("careful")
print(buf.getvalue(), end="")""",
            output="INFO:shown\nWARNING:careful",
            point="Logging can be turned up or down without editing every message.",
        ),
        Slide(
            title="Reading a traceback (described)",
            text="Read a traceback from the bottom. The last line names the error and its message; the lines above show the chain of calls that led there, with the file and line number of each. Your own code's line nearest the bottom is usually where to look first.",
            point="Bottom line first: what went wrong. Then climb up to where it happened.",
        ),
        Slide(
            title="Rubber-duck debugging (described)",
            text="Explain your code, line by line and out loud, to a rubber duck or an empty chair. Saying what each line should do often makes you notice the line that does something else. Writing the question for a forum often finds the answer before you post it.",
            point="If you cannot explain a line simply, that line is where the bug lives.",
        ),
        Slide(
            title="Bisect a bug by halving",
            text="If something worked before and is broken now, check the middle of the range. Each check cuts the search in half, so a hundred changes need only about seven checks. This loop finds the first bad number.",
            code=r"""def is_bad(i):
    return i >= 37
lo, hi = 0, 100
while lo < hi:
    mid = (lo + hi) // 2
    if is_bad(mid):
        hi = mid
    else:
        lo = mid + 1
print(lo)""",
            output="37",
            point="git bisect does the same thing across your commits.",
        ),
    ),
)
