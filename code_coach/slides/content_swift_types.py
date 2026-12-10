"""Structs, Classes and Enums (Swift): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="swift-types",
    title="Structs, Classes and Enums",
    language="swift",
    blurb="Structs and memberwise init, mutating, computed properties, value versus reference, classes and "
    "inheritance, enums with raw and associated values, protocols, extensions and Equatable.",
    slides=(
        Slide(
            title="Structs",
            text="A struct groups data and the functions that use it. Swift writes a memberwise initialiser for you, with a parameter for each property.",
            code=r"""struct Point {
    var x: Double
    var y: Double
    func distance() -> Double { (x * x + y * y).squareRoot() }
}
let p = Point(x: 3, y: 4)
print(p.distance(), p)""",
            output="5.0 Point(x: 3.0, y: 4.0)",
            point="struct: data plus behaviour, with a free initialiser.",
        ),
        Slide(
            title="mutating methods",
            text="A struct's methods cannot change its properties unless they are marked mutating, and then only on a var.",
            code=r"""struct Counter {
    var count = 0
    mutating func increment(by n: Int = 1) { count += n }
}
var c = Counter()
c.increment()
c.increment(by: 5)
print(c.count)
// let fixed = Counter(); fixed.increment()  would not compile""",
            output="6",
            point="Changing a struct takes mutating and a var.",
        ),
        Slide(
            title="Computed properties",
            text="A computed property looks like a stored one but is worked out each time it is read, so it can never fall out of date.",
            code=r"""struct Rect {
    var width: Double, height: Double
    var area: Double { width * height }
    var isSquare: Bool { width == height }
}
var r = Rect(width: 2, height: 3)
print(r.area, r.isSquare)
r.width = 3
print(r.area, r.isSquare)""",
            output="6.0 false\n9.0 true",
            point="Derive values with computed properties instead of storing them.",
        ),
        Slide(
            title="Structs copy, classes share",
            text="Assigning a struct copies it. Assigning a class instance shares it: both names refer to one object, so a change through one shows through the other.",
            code=r"""struct SPoint { var x = 0 }
class CPoint { var x = 0 }
var s1 = SPoint(); var s2 = s1; s2.x = 9
let c1 = CPoint(); let c2 = c1; c2.x = 9
print(s1.x, c1.x)""",
            output="0 9",
            point="struct = value (copied). class = reference (shared).",
        ),
        Slide(
            title="Classes and inheritance",
            text="Classes can inherit. A subclass calls super.init and marks replaced methods with override. Classes need their own initialisers.",
            code=r"""class Animal {
    let name: String
    init(name: String) { self.name = name }
    func speak() -> String { "\(name) makes a sound" }
}
class Cat: Animal {
    override func speak() -> String { "\(name) meows" }
}
let pet: Animal = Cat(name: "Tom")
print(pet.speak())""",
            output="Tom meows",
            point="Prefer structs; reach for classes for shared identity or inheritance.",
        ),
        Slide(
            title="Enums with raw values",
            text="An enum lists a fixed set of cases. Raw values attach a stored constant to each, and init(rawValue:) turns a raw value back into a case, if it is valid.",
            code=r"""enum Planet: Int {
    case mercury = 1, venus, earth
}
print(Planet.earth.rawValue)
print(Planet(rawValue: 2) == .venus)
print(Planet(rawValue: 9) == nil)""",
            output="3\ntrue\ntrue",
            point="Raw values map cases to constants; init(rawValue:) may fail.",
        ),
        Slide(
            title="Associated values",
            text="Each enum case can carry its own data, of its own types. A switch unpacks it. This models 'one of several shapes of data' safely.",
            code=r"""enum Payment {
    case cash, card(last4: String), voucher(code: String, amount: Int)
}
for p in [Payment.cash, .card(last4: "4242"), .voucher(code: "XMAS", amount: 10)] {
    switch p {
    case .cash: print("cash")
    case .card(let last4): print("card ending", last4)
    case .voucher(_, let amount): print("voucher worth", amount)
    }
}""",
            output="cash\ncard ending 4242\nvoucher worth 10",
            point="Enums with associated values model alternatives with data.",
        ),
        Slide(
            title="Protocols",
            text="A protocol lists what a type must provide. Any struct, class or enum can conform, and code can accept 'anything that conforms'.",
            code=r"""protocol Shape { var area: Double { get } }
struct Square: Shape { var side: Double; var area: Double { side * side } }
struct Circle: Shape { var r: Double; var area: Double { 3 * r * r } }
let shapes: [any Shape] = [Square(side: 2), Circle(r: 1)]
print(shapes.map(\.area))""",
            output="[4.0, 3.0]",
            point="Program against protocols, not concrete types.",
        ),
        Slide(
            title="Extensions",
            text="An extension adds methods and computed properties to an existing type, even one you did not write, such as Int.",
            code=r"""extension Int {
    var isEven: Bool { self % 2 == 0 }
    func times(_ action: () -> Void) { for _ in 0..<self { action() } }
}
print(4.isEven, 7.isEven)
3.times { print("hi") }""",
            output="true false\nhi\nhi\nhi",
            point="extension Type { ... } adds abilities to any type.",
        ),
        Slide(
            title="Equatable, Hashable, Comparable",
            text="Declaring conformance to Equatable or Hashable makes Swift write == and hashing for you, comparing every property. Comparable needs one < function.",
            code=r"""struct Version: Hashable, Comparable {
    let major: Int, minor: Int
    static func < (a: Version, b: Version) -> Bool {
        (a.major, a.minor) < (b.major, b.minor)
    }
}
let v = [Version(major: 1, minor: 10), Version(major: 1, minor: 2)]
print(v[0] == v[1], v.max()!.minor, Set(v + v).count)""",
            output="false 10 2",
            point="Conform to Equatable/Hashable and Swift writes the code.",
        ),
        Slide(
            title="Protocol extensions",
            text="An extension on a protocol gives every conforming type a method for free. This is how much of Swift's standard library is built.",
            code=r"""protocol Describable { var name: String { get } }
extension Describable {
    func describe() -> String { "This is \(name)." }
}
struct Dog: Describable { let name: String }
struct City: Describable { let name: String }
print(Dog(name: "Rex").describe())
print(City(name: "Leeds").describe())""",
            output="This is Rex.\nThis is Leeds.",
            point="Protocol extensions share behaviour without inheritance.",
        ),
        Slide(
            title="Initialisers that check",
            text="An init? can fail and return nil, so an invalid value can never exist. Callers must deal with the optional.",
            code=r"""struct Percent {
    let value: Int
    init?(_ value: Int) {
        guard (0...100).contains(value) else { return nil }
        self.value = value
    }
}
print(Percent(50)?.value ?? -1, Percent(150)?.value ?? -1)""",
            output="50 -1",
            point="init? rejects invalid input at creation time.",
        ),
    ),
)
