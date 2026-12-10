"""Collections and Closures (Swift): a passive deck. Every `output` was worked out by hand and tests/test_slides.py
runs each `code` as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="swift-collections",
    title="Collections and Closures",
    language="swift",
    blurb="Arrays, safe indexing, dictionaries and their default subscript, unordered dictionaries, sets, closures, "
    "map/filter/reduce, sorting, grouping and value-type copies.",
    slides=(
        Slide(
            title="Arrays",
            text="An array holds values of one type in order. append adds at the end and insert at a position. A let array cannot be changed at all.",
            code=r"""var names = ["Ada", "Linus"]
names.append("Grace")
names.insert("Alan", at: 0)
print(names)
print(names.count, names.first ?? "", names[2])""",
            output='["Alan", "Ada", "Linus", "Grace"]\n4 Alan Linus',
            point="var arrays change; let arrays are frozen.",
        ),
        Slide(
            title="Indexing out of range",
            text="names[10] on a short array crashes. first, last and indices.contains give safe ways to ask before you read.",
            code=r"""let names = ["Ada", "Linus"]
let i = 10
if names.indices.contains(i) {
    print(names[i])
} else {
    print("no item at", i)
}
print(names.last ?? "empty")""",
            output="no item at 10\nLinus",
            point="Check indices before subscripting, or use first/last.",
        ),
        Slide(
            title="Dictionaries",
            text="A dictionary maps keys to values. Looking up a key gives an optional, because the key might not be there. Assigning nil removes a key.",
            code=r"""var ages = ["Ada": 36, "Linus": 28]
ages["Grace"] = 45
ages["Linus"] = nil
print(ages["Ada"] ?? 0, ages["Linus"] ?? 0, ages.count)""",
            output="36 0 2",
            point="dict[key] is optional; dict[key] = nil removes it.",
        ),
        Slide(
            title="Dictionaries have no order",
            text="Swift deliberately scrambles dictionary order, differently on each run. Sort the keys whenever order matters, such as for display.",
            code=r"""let stock = ["pen": 3, "ink": 0, "cap": 7]
for key in stock.keys.sorted() {
    print(key, stock[key]!)
}""",
            output="cap 7\nink 0\npen 3",
            point="Never rely on dictionary order: sort the keys.",
        ),
        Slide(
            title="Counting with a default",
            text="dict[key, default: 0] reads 0 for a missing key, so += 1 counts in one line.",
            code=r"""var counts: [String: Int] = [:]
for word in "the cat the hat".split(separator: " ") {
    counts[String(word), default: 0] += 1
}
print(counts.sorted { $0.key < $1.key }.map { "\($0.key)=\($0.value)" })""",
            output='["cat=1", "hat=1", "the=2"]',
            point="dict[key, default: 0] += 1 counts anything.",
        ),
        Slide(
            title="Sets",
            text="A Set holds each value once, with fast membership tests and set algebra. Like dictionaries, sets have no order, so sort to print.",
            code=r"""let a: Set = [1, 2, 3]
let b: Set = [2, 3, 4]
print(a.contains(2))
print(a.union(b).sorted(), a.intersection(b).sorted(), a.subtracting(b).sorted())""",
            output="true\n[1, 2, 3, 4] [2, 3] [1]",
            point="Set: uniqueness and fast contains.",
        ),
        Slide(
            title="Closures",
            text="A closure is a function without a name, written in braces. Swift can infer the types, and $0 names the first argument.",
            code=r"""let add: (Int, Int) -> Int = { a, b in a + b }
let double = { (n: Int) in n * 2 }
print(add(2, 3), double(4))
print([3, 1, 2].sorted { $0 > $1 })""",
            output="5 8\n[3, 2, 1]",
            point="{ params in body }, or $0, $1 for short closures.",
        ),
        Slide(
            title="map, filter, reduce",
            text="map transforms every item, filter keeps those that pass a test, and reduce combines them into one value. Each returns a new value and leaves the original alone.",
            code=r"""let nums = [1, 2, 3, 4, 5, 6]
let evenSquares = nums.filter { $0 % 2 == 0 }.map { $0 * $0 }
let total = nums.reduce(0, +)
print(evenSquares, total)""",
            output="[4, 16, 36] 21",
            point="filter, map, reduce: say what, not how.",
        ),
        Slide(
            title="Sorting records",
            text="sorted(by:) takes a closure that says whether the first item comes before the second. Sorting by a key path reads naturally.",
            code=r"""struct User { let name: String; let age: Int }
let users = [User(name: "Grace", age: 45), User(name: "Ada", age: 36), User(name: "Linus", age: 28)]
print(users.sorted { $0.age < $1.age }.map(\.name))
print(users.sorted { $0.name < $1.name }.map(\.name))""",
            output='["Linus", "Ada", "Grace"]\n["Ada", "Grace", "Linus"]',
            point="sorted { $0.key < $1.key } sorts by any field.",
        ),
        Slide(
            title="Grouping",
            text="Dictionary(grouping:by:) sorts items into buckets by a key you compute.",
            code=r"""let words = ["apple", "avocado", "banana", "blueberry", "cherry"]
let byLetter = Dictionary(grouping: words) { $0.first! }
for letter in byLetter.keys.sorted() {
    print(letter, byLetter[letter]!.count)
}""",
            output="a 2\nb 2\nc 1",
            point="Dictionary(grouping:by:) builds buckets in one call.",
        ),
        Slide(
            title="Arrays are values",
            text="Assigning an array copies it: changing the copy does not touch the original. Swift makes this cheap by copying only when one side actually changes.",
            code=r"""var a = [1, 2, 3]
var b = a
b.append(4)
print(a, b)""",
            output="[1, 2, 3] [1, 2, 3, 4]",
            point="Swift collections are values: = makes an independent copy.",
        ),
        Slide(
            title="Lazy work",
            text=".lazy delays map and filter until results are needed, so taking the first few from a huge or endless sequence does only the work required.",
            code=r"""var checked = 0
let firstBig = (1...1_000_000).lazy
    .map { n -> Int in checked += 1; return n * n }
    .first { $0 > 50 }
print(firstBig ?? 0, checked)""",
            output="64 8",
            point=".lazy processes items only as they are needed.",
        ),
    ),
)
