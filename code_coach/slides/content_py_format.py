"""The Formatting Mini-Language: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 47

DECK = Deck(
    id="py-format",
    title="The Formatting Mini-Language",
    language="python",
    blurb="Width, alignment, fill, precision, separators, signs, bases, nested specs, dates and aligned tables.",
    slides=(
        Slide(
            title="f-string basics",
            text="Put an expression in braces inside f'...' and Python computes it and inserts the text. Any expression works. To print a real brace, double it.",
            code=r"""name = "Ann"
n = 3
print(f"{name} has {n} cats")
print(f"{n + 1}")
print(f"{name.upper()}")
print(f"{{braces}}")""",
            output="Ann has 3 cats\n4\nANN\n{braces}",
            point="{expr} inside f'' is replaced by its value; {{ }} are literal braces.",
        ),
        Slide(
            title="Width and alignment",
            text="After a colon comes the format spec. A number sets the minimum width. < left-aligns, > right-aligns and ^ centres. Text defaults to left, numbers to right.",
            code=r"""s = "ab"
print(f"[{s:6}]")
print(f"[{s:>6}]")
print(f"[{s:^6}]")
print(f"[{42:6}]")""",
            output="[ab    ]\n[    ab]\n[  ab  ]\n[    42]",
            point="{value:<width} left, :>width right, :^width centre.",
        ),
        Slide(
            title="A fill character",
            text="Put any one character just before the alignment sign and the padding uses it instead of spaces.",
            code=r"""print(f"{'ab':*^8}")
print(f"{'ab':-<6}")
print(f"{7:.>5}")
print(f"{'x':=>4}")""",
            output="***ab***\nab----\n....7\n===x",
            point="The spec order is fill, align, then width: {:*^8}.",
        ),
        Slide(
            title="Zero padding",
            text="A 0 before the width pads numbers with zeros, and the sign stays in front. It also works with a float's precision.",
            code=r"""print(f"{7:03}")
print(f"{42:05d}")
print(f"{-5:04}")
print(f"{3.14159:08.2f}")""",
            output="007\n00042\n-005\n00003.14",
            point="{n:05} pads a number to 5 characters with leading zeros.",
        ),
        Slide(
            title="Precision for floats",
            text="A dot and a number set the digits after the point when the type is f. Without a type, the number counts all significant digits. Half cases go to the even digit.",
            code=r"""x = 3.14159
print(f"{x:.2f}")
print(f"{x:.0f}")
print(f"{x:.3}")
print(f"{2.5:.0f}")
print(f"[{1234.5:10.1f}]")""",
            output="3.14\n3\n3.14\n2\n[    1234.5]",
            point=".2f means two digits after the point; width comes first.",
        ),
        Slide(
            title="Thousands separators",
            text="A comma in the spec groups digits by thousands. An underscore does the same with underscores. Both combine with a precision.",
            code=r"""print(f"{1234567:,}")
print(f"{1234567:_}")
print(f"{1234567.891:,.2f}")""",
            output="1,234,567\n1_234_567\n1,234,567.89",
            point="{n:,} adds thousands separators; {n:,.2f} adds two decimals too.",
        ),
        Slide(
            title="Percent",
            text="The % type multiplies by 100 and adds a percent sign. The default is six decimals, so you nearly always give a precision.",
            code=r"""print(f"{0.256:%}")
print(f"{0.256:.1%}")
print(f"{1:.0%}")
print(f"{3/8:.1%}")""",
            output="25.600000%\n25.6%\n100%\n37.5%",
            point="Give it a fraction: 0.256 becomes 25.6%.",
        ),
        Slide(
            title="Signs",
            text="By default only negative numbers get a sign. A + shows the sign on every number, and a space leaves room for it so columns line up.",
            code=r"""print(f"{5:+}")
print(f"{-5:+}")
print(f"[{5: }]")
print(f"{3.5:+.1f}")""",
            output="+5\n-5\n[ 5]\n+3.5",
            point="+ always shows the sign; a space reserves its place.",
        ),
        Slide(
            title="Integer bases",
            text="The types b, o, x and X print an integer in binary, octal and hex (lower or upper case). A # adds the 0b, 0o or 0x prefix.",
            code=r"""print(f"{10:b}")
print(f"{10:o}")
print(f"{255:x}")
print(f"{255:X}")
print(f"{255:#x}")
print(f"{10:#b}")
print(f"{10:#o}")
print(f"{5:08b}")""",
            output="1010\n12\nff\nFF\n0xff\n0b1010\n0o12\n00000101",
            point="{n:08b} is a handy way to show 8 binary digits.",
        ),
        Slide(
            title="Scientific notation",
            text="The e type writes a number as mantissa and exponent. The g type picks the shorter of plain or exponent style and drops trailing zeros.",
            code=r"""print(f"{12345.678:e}")
print(f"{12345.678:.2e}")
print(f"{0.00012:.1e}")
print(f"{1e6:g}")
print(f"{123456:g}")""",
            output="1.234568e+04\n1.23e+04\n1.2e-04\n1e+06\n123456",
            point=".2e means two digits after the point in scientific form.",
        ),
        Slide(
            title="Nested specs",
            text="A spec may contain its own braces, filled in from variables. That lets the width, precision, fill or even the alignment come from data.",
            code=r"""x = 3.14159
w, p = 10, 3
print(f"[{x:{w}.{p}f}]")
print(f"{'hi':{'*'}^{6}}")
a = ">"
print(f"[{'ab':{a}5}]")""",
            output="[     3.142]\n**hi**\n[   ab]",
            point="{x:{w}.{p}f} reads width and precision from variables.",
        ),
        Slide(
            title="!r, !s and = for debugging",
            text="!s uses str and !r uses repr (quotes and escapes shown). An = after the expression prints its own source text, then the value: perfect for quick debugging (Python 3.8+).",
            code=r"""name = "Ann"
print(f"{name!s} {name!r}")
print(f"{name=}")
n = 5
print(f"{n * 2=}")
print(f"{n=:03d}")""",
            output="Ann 'Ann'\nname='Ann'\nn * 2=10\nn=005",
            point="f'{x=}' prints x=value, using repr, without retyping the name.",
        ),
        Slide(
            title="Dates in f-strings",
            text="A date or datetime takes strftime codes as its spec: %Y year, %m month number, %d day, %B month name, %A weekday name. Here the date is fixed so the output never changes.",
            code=r"""from datetime import date
d = date(2024, 3, 9)
print(f"{d:%Y-%m-%d}")
print(f"{d:%d/%m/%y}")
print(f"{d:%B %d, %Y}")
print(f"{d:%A}")""",
            output="2024-03-09\n09/03/24\nMarch 09, 2024\nSaturday",
            point="The part after the colon goes straight to strftime.",
        ),
        Slide(
            title="format() and str.format",
            text="The same mini-language works outside f-strings. The built-in format(value, spec) takes just a spec, and str.format fills {} slots by position or by name.",
            code=r"""print(format(3.14159, ".2f"))
print("{:>5}|{:<5}|".format("a", "b"))
print("{0}-{1}-{0}".format("x", "y"))
print("{n:03}".format(n=7))""",
            output="3.14\n    a|b    |\nx-y-x\n007",
            point="f'{x:spec}', format(x, 'spec') and '{:spec}'.format(x) agree.",
        ),
        Slide(
            title="Building an aligned table",
            text="Give each column a fixed width and an alignment: text left, numbers right. Every row then lines up, however long the values are.",
            code=r"""rows = [("apple", 3, 0.5), ("kiwi", 12, 0.25)]
print(f"{'item':<8}{'qty':>4}{'price':>8}")
for name, q, p in rows:
    print(f"{name:<8}{q:>4}{p:>8.2f}")""",
            output="item     qty   price\napple      3    0.50\nkiwi      12    0.25",
            point="Same width in the header and in the rows keeps columns straight.",
        ),
    ),
)
