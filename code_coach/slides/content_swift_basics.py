"""Swift Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code`
as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="swift-basics",
    title="Swift Basics",
    language="swift",
    blurb="print and interpolation, let versus var, type inference and annotations, numbers that never mix silently, "
    "strings, Character, tuples, ranges and functions.",
    slides=(
        Slide(
            title="Your first program",
            text="A Swift script runs from top to bottom: no main function needed. print writes a line.",
            code=r"""print("Hello, Swift!")""",
            output="Hello, Swift!",
            point="print(...) writes a line.",
        ),
        Slide(
            title="let and var",
            text="let makes a constant that can never change; var makes a variable. Swift prefers let, and the compiler suggests it when a var is never changed.",
            code=r"""let name = "Ada"
var age = 36
age += 1
// name = "Grace"  would not compile: name is a let
print(name, age)""",
            output="Ada 37",
            point="Use let by default; var only when the value must change.",
        ),
        Slide(
            title="String interpolation",
            text="\\( ) inside a string inserts any value or expression.",
            code=r"""let item = "pen"
let price = 2.5
let count = 4
print("\(count) \(item)s cost \(price * Double(count))")""",
            output="4 pens cost 10.0",
            point="\"\\(value)\" puts a value into a string.",
        ),
        Slide(
            title="Types are inferred",
            text="Swift works out each type from the starting value. You can still write it after a colon when you want a different type than the default.",
            code=r"""let count = 3            // Int
let ratio = 0.5          // Double
let total: Double = 3    // annotated
print(type(of: count), type(of: ratio), total)""",
            output="Int Double 3.0",
            point="name: Type annotates; otherwise Swift infers.",
        ),
        Slide(
            title="Numbers never mix silently",
            text="Swift will not add an Int to a Double without being told. Convert one explicitly, which forces you to decide what you mean.",
            code=r"""let whole = 7
let half = 0.5
// whole * half  would not compile
print(Double(whole) * half)
print(whole / 2, whole % 2)""",
            output="3.5\n3 1",
            point="Convert explicitly: Double(x), Int(y).",
        ),
        Slide(
            title="Overflow is an error",
            text="Going past an Int's range crashes the program instead of wrapping around. When wrapping is really wanted, the &+ operator says so.",
            code=r"""let big = Int8.max
print(big)
print(big &+ 1)
// big + 1  would stop the program: overflow""",
            output="127\n-128",
            point="Overflow traps in Swift; &+ wraps on purpose.",
        ),
        Slide(
            title="Strings",
            text="Strings are values with many helpers. count counts characters as people see them, even emoji built from several code points.",
            code=r"""let s = "Hello"
print(s.count, s.uppercased(), s.hasPrefix("He"))
print(s + ", world")
print("👍🏽".count)""",
            output="5 HELLO true\nHello, world\n1",
            point="count counts visible characters, not bytes.",
        ),
        Slide(
            title="Multi-line strings",
            text="Triple quotes start a multi-line string. Indentation up to the closing quotes is removed.",
            code=r'''let poem = """
    Roses are red,
      violets are blue
    """
print(poem)''',
            output="Roses are red,\n  violets are blue",
            point="Triple quotes for text that spans lines.",
        ),
        Slide(
            title="Tuples",
            text="A tuple groups a few values, optionally with names. It can be unpacked into separate constants in one go.",
            code=r"""let point = (x: 3, y: 4)
print(point.x + point.y)
let (name, age) = ("Ada", 36)
print(name, age)""",
            output="7\nAda 36",
            point="Tuples bundle a few values without declaring a type.",
        ),
        Slide(
            title="Functions",
            text="Parameters have labels that the caller writes too, which makes calls read like sentences. An underscore drops the label.",
            code=r"""func greet(person name: String, times: Int = 1) -> String {
    Array(repeating: "Hi \(name)!", count: times).joined(separator: " ")
}
func square(_ n: Int) -> Int { n * n }
print(greet(person: "Ada", times: 2))
print(square(5))""",
            output="Hi Ada! Hi Ada!\n25",
            point="Argument labels make calls read clearly; _ removes one.",
        ),
        Slide(
            title="Ranges",
            text="1...3 includes both ends; 1..<3 stops before the end. Ranges drive loops and slices.",
            code=r"""for i in 1...3 { print("closed", i) }
for i in 1..<3 { print("half-open", i) }
print(Array(stride(from: 0, to: 10, by: 4)))""",
            output="closed 1\nclosed 2\nclosed 3\nhalf-open 1\nhalf-open 2\n[0, 4, 8]",
            point="a...b includes b; a..<b does not.",
        ),
        Slide(
            title="Conversions that can fail",
            text="Int(\"42\") gives a number, but Int(\"abc\") cannot, so the result is optional: a value or nil. The next deck is all about optionals.",
            code=r"""let good = Int("42")
let bad = Int("abc")
print(good ?? 0, bad ?? 0)
print(bad == nil)""",
            output="42 0\ntrue",
            point="Failable conversions return optionals.",
        ),
    ),
)
