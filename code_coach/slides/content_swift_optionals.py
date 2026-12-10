"""Optionals (Swift): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="swift-optionals",
    title="Optionals",
    language="swift",
    blurb="What nil means, String?, ??, if let, guard let, several unwraps at once, optional chaining, map, force "
    "unwrapping and why it crashes, and compactMap.",
    slides=(
        Slide(
            title="Values that might be missing",
            text="An ordinary String always holds a string. A String? may hold one or may be nil. The type itself tells you which values could be missing.",
            code=r"""var nickname: String? = nil
print(nickname == nil)
nickname = "Ace"
print(nickname ?? "none")
// let s: String = nil  would not compile""",
            output="true\nAce",
            point="T? means 'a T, or nil'. Plain T can never be nil.",
        ),
        Slide(
            title="?? gives a default",
            text="a ?? b unwraps a if it holds a value, and otherwise gives b. It is the shortest way to deal with a missing value.",
            code=r"""let scores = ["Ada": 90]
let ada = scores["Ada"] ?? 0
let bob = scores["Bob"] ?? 0
print(ada, bob)""",
            output="90 0",
            point="optional ?? default: unwrap or fall back.",
        ),
        Slide(
            title="if let unwraps",
            text="if let runs its block only when the optional holds a value, and inside it the name is a plain, non-optional value. You can reuse the same name.",
            code=r"""let input = "42"
if let n = Int(input) {
    print("doubled:", n * 2)
} else {
    print("not a number")
}
let maybe: Int? = 5
if let maybe { print("got", maybe) }""",
            output="doubled: 84\ngot 5",
            point="if let x = optional { use x safely here }",
        ),
        Slide(
            title="guard let for early exit",
            text="guard let unwraps and keeps the value for the rest of the function. If the value is missing, the else must leave.",
            code=r"""func greet(_ name: String?) -> String {
    guard let name, !name.isEmpty else { return "Hello, stranger" }
    return "Hello, \(name)"
}
print(greet("Ada"))
print(greet(nil))
print(greet(""))""",
            output="Hello, Ada\nHello, stranger\nHello, stranger",
            point="guard let: unwrap once, use for the rest of the function.",
        ),
        Slide(
            title="Unwrapping several at once",
            text="One if let can unwrap several optionals and test conditions, separated by commas. The block runs only if all of them succeed.",
            code=r"""let a = Int("3"), b = Int("4"), c = Int("x")
if let a, let b, a < b {
    print("both numbers, \(a) < \(b)")
}
if let a, let c {
    print(a + c)
} else {
    print("c was not a number")
}""",
            output="both numbers, 3 < 4\nc was not a number",
            point="Commas in if let mean 'and': all must succeed.",
        ),
        Slide(
            title="Optional chaining",
            text="a?.b?.c reads through a chain of optionals. If any link is nil, the whole expression is nil instead of a crash.",
            code=r"""struct Address { var city: String }
struct User { var address: Address? }
let withAddress = User(address: Address(city: "Leeds"))
let without = User(address: nil)
print(withAddress.address?.city ?? "unknown")
print(without.address?.city ?? "unknown")
print(without.address?.city.count as Any)""",
            output="Leeds\nunknown\nnil",
            point="?. stops at the first nil and gives nil.",
        ),
        Slide(
            title="map on an optional",
            text="map applies a function to the value inside, if there is one, and keeps nil as nil. It avoids a whole if let for a small change.",
            code=r"""let name: String? = "ada"
let missing: String? = nil
print(name.map { $0.uppercased() } ?? "-")
print(missing.map { $0.uppercased() } ?? "-")""",
            output="ADA\n-",
            point="optional.map { ... } transforms only if present.",
        ),
        Slide(
            title="Force unwrapping with !",
            text="value! takes the value out and crashes the program if it is nil. Use it only when nil would be a programmer's mistake that should stop everything.",
            code=r"""let port = Int("8080")!
print(port + 1)
// Int("http")!  would crash: unexpectedly found nil""",
            output="8081",
            point="! means 'crash if nil': rare, deliberate, and never for user input.",
        ),
        Slide(
            title="Printing an optional",
            text="Printing an optional directly shows Optional(...), and Swift warns you about it. Unwrap it, or give a default, before printing.",
            code=r"""let count: Int? = 3
print(count as Any)
print(count ?? 0)
print("\(count.map(String.init) ?? "none") items")""",
            output="Optional(3)\n3\n3 items",
            point="Unwrap before printing, or you see Optional(...).",
        ),
        Slide(
            title="compactMap drops the nils",
            text="compactMap transforms each item and throws away the nil results. Turning user input into numbers is the classic use.",
            code=r"""let raw = ["1", "two", "3", ""]
let numbers = raw.compactMap { Int($0) }
print(numbers, numbers.reduce(0, +))""",
            output="[1, 3] 4",
            point="compactMap = map, then drop the nils.",
        ),
        Slide(
            title="Optional comparisons",
            text="Two optionals can be compared with ==, and nil equals nil. Ordering with < needs real values, so unwrap first.",
            code=r"""let a: Int? = 5
let b: Int? = nil
print(a == 5, b == nil, a == b)
if let a, a > 3 { print("a is big") }""",
            output="true true false\na is big",
            point="== works on optionals; unwrap before using <.",
        ),
        Slide(
            title="Implicitly unwrapped (avoid)",
            text="A type written Int! is unwrapped automatically on every use, and crashes if nil. It exists for older Apple APIs; in your own code, prefer a real optional or a value.",
            code=r"""var setLater: Int! = nil
setLater = 10
let doubled: Int = setLater * 2
print(doubled)""",
            output="20",
            point="Avoid T! in your own code: it hides a crash.",
        ),
    ),
)
