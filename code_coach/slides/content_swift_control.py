"""Decisions and Loops (Swift): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="swift-control",
    title="Decisions and Loops",
    language="swift",
    blurb="if, if as an expression, switch with ranges, tuples and where, exhaustive switches, guard, for-in, "
    "enumerated, while, repeat-while, labelled loops and FizzBuzz.",
    slides=(
        Slide(
            title="if / else",
            text="Conditions need no brackets but braces are required. A condition must be a real Bool: Swift has no truthy numbers or strings.",
            code=r"""let temp = 25
if temp > 30 {
    print("hot")
} else if temp > 20 {
    print("warm")
} else {
    print("cold")
}""",
            output="warm",
            point="Conditions must be Bool; braces are always required.",
        ),
        Slide(
            title="if as an expression",
            text="if and switch can produce a value directly. Each branch gives one value, and the constant is set to whichever runs.",
            code=r"""let n = 7
let kind = if n % 2 == 0 { "even" } else { "odd" }
print(n, "is", kind)""",
            output="7 is odd",
            point="let x = if cond { a } else { b }",
        ),
        Slide(
            title="switch on ranges",
            text="A Swift switch can match ranges and lists of values. There is no fall-through, so no break is needed.",
            code=r"""let score = 84
switch score {
case 90...100: print("A")
case 80..<90: print("B")
case 0..<80: print("C or below")
default: print("invalid")
}""",
            output="B",
            point="switch matches ranges; cases never fall through.",
        ),
        Slide(
            title="switch must be exhaustive",
            text="Every possible value must be handled, or the code does not compile. With an enum, listing every case means no default is needed.",
            code=r"""enum Light { case red, amber, green }
let light = Light.amber
let action = switch light {
case .red: "stop"
case .amber: "get ready"
case .green: "go"
}
print(action)""",
            output="get ready",
            point="The compiler checks every case is covered.",
        ),
        Slide(
            title="Tuples and where",
            text="switch can match tuples, ignore parts with _, bind values with let, and add conditions with where.",
            code=r"""for point in [(0, 0), (3, 0), (2, 2), (1, 5)] {
    switch point {
    case (0, 0): print("origin")
    case (_, 0): print("on the x axis")
    case let (x, y) where x == y: print("diagonal at \(x)")
    default: print("somewhere else")
    }
}""",
            output="origin\non the x axis\ndiagonal at 2\nsomewhere else",
            point="Patterns in switch: _, let bindings and where.",
        ),
        Slide(
            title="guard: exit early",
            text="guard checks a condition and, if it fails, must leave the function. The rest of the function then runs knowing the condition holds.",
            code=r"""func ticketPrice(age: Int) -> String {
    guard age >= 0 else { return "invalid age" }
    guard age >= 18 else { return "child: 5" }
    return "adult: 10"
}
print(ticketPrice(age: -1))
print(ticketPrice(age: 12))
print(ticketPrice(age: 40))""",
            output="invalid age\nchild: 5\nadult: 10",
            point="guard ... else { return } keeps the main path unindented.",
        ),
        Slide(
            title="for-in",
            text="for-in walks through any sequence: an array, a range, a string's characters.",
            code=r"""let scores = [70, 85, 92]
var total = 0
for s in scores {
    total += s
}
print(total, total / scores.count)""",
            output="247 82",
            point="for item in collection visits each item.",
        ),
        Slide(
            title="Positions with enumerated",
            text="enumerated() pairs each item with its position, counting from 0.",
            code=r"""for (i, name) in ["Ada", "Linus"].enumerated() {
    print(i, name)
}""",
            output="0 Ada\n1 Linus",
            point="Need the index too? Use enumerated().",
        ),
        Slide(
            title="while and repeat-while",
            text="while checks before each round. repeat { } while checks after, so it always runs at least once.",
            code=r"""var n = 1
while n < 100 { n *= 3 }
print(n)
var tries = 10
repeat {
    print("try", tries)
    tries += 1
} while tries < 3""",
            output="243\ntry 10",
            point="repeat-while always runs once.",
        ),
        Slide(
            title="break and continue",
            text="continue skips to the next round; break leaves the loop.",
            code=r"""var odds: [Int] = []
for i in 1...10 {
    if i % 2 == 0 { continue }
    if i > 7 { break }
    odds.append(i)
}
print(odds)""",
            output="[1, 3, 5, 7]",
            point="continue skips a round; break ends the loop.",
        ),
        Slide(
            title="Labelled loops",
            text="Give an outer loop a label and break label leaves it from inside an inner loop.",
            code=r"""outer: for i in 1...3 {
    for j in 1...3 where i * j == 4 {
        print(i, j)
        break outer
    }
}""",
            output="2 2",
            point="break label exits several loops at once.",
        ),
        Slide(
            title="Putting it together: FizzBuzz",
            text="Switching on a tuple of two remainders states all four cases side by side.",
            code=r"""let words = (1...15).map { i in
    switch (i % 3, i % 5) {
    case (0, 0): "FizzBuzz"
    case (0, _): "Fizz"
    case (_, 0): "Buzz"
    default: String(i)
    }
}
print(words.joined(separator: " "))""",
            output="1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz",
            point="Switch on a tuple to cover combined conditions clearly.",
        ),
    ),
)
