"""Errors, Generics and Concurrency (Swift): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` as a Swift script (`swift main.swift`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="swift-advanced",
    title="Errors, Generics and Concurrency",
    language="swift",
    blurb="throws and do/catch, try? and try!, defer, Result, generics with constraints, some versus any, Codable "
    "JSON, async/await, task groups and actors.",
    slides=(
        Slide(
            title="Throwing errors",
            text="A function marked throws can fail with an Error. Callers must write try, inside a do/catch that handles the failure. Errors are often an enum.",
            code=r"""enum BankError: Error { case insufficient(shortBy: Int) }
func withdraw(_ amount: Int, from balance: Int) throws -> Int {
    guard amount <= balance else { throw BankError.insufficient(shortBy: amount - balance) }
    return balance - amount
}
do {
    print(try withdraw(30, from: 100))
    print(try withdraw(150, from: 100))
} catch BankError.insufficient(let short) { print("short by", short) }""",
            output="70\nshort by 50",
            point="throws marks failure; try marks every call that can fail.",
        ),
        Slide(
            title="try? and try!",
            text="try? turns an error into nil when you only care whether it worked. try! crashes on an error, for failures that would be a bug.",
            code=r"""enum ParseError: Error { case notANumber }
func parse(_ s: String) throws -> Int {
    guard let n = Int(s) else { throw ParseError.notANumber }
    return n
}
print((try? parse("12")) ?? -1)
print((try? parse("x")) ?? -1)""",
            output="12\n-1",
            point="try? = 'nil on failure'; try! = 'crash on failure'.",
        ),
        Slide(
            title="defer",
            text="A defer block runs when the current scope ends, however it ends: normal return or thrown error. It keeps clean-up next to the set-up it undoes.",
            code=r"""func work(fail: Bool) throws {
    print("open")
    defer { print("close") }
    if fail { throw CancellationError() }
    print("working")
}
try? work(fail: false)
try? work(fail: true)""",
            output="open\nworking\nclose\nopen\nclose",
            point="defer guarantees clean-up on every exit path.",
        ),
        Slide(
            title="Result",
            text="Result<Success, Failure> stores either a value or an error, so a failure can be passed around and dealt with later. get() turns it back into a throwing call.",
            code=r"""enum NetError: Error { case offline }
func fetch(_ ok: Bool) -> Result<String, NetError> {
    ok ? .success("data") : .failure(.offline)
}
for ok in [true, false] {
    switch fetch(ok) {
    case .success(let body): print("got", body)
    case .failure(let err): print("failed:", err)
    }
}""",
            output="got data\nfailed: offline",
            point="Result stores success or failure as a value.",
        ),
        Slide(
            title="Generics",
            text="A generic function works for any type, written as a placeholder in angle brackets. A constraint such as Comparable says what the type must be able to do.",
            code=r"""func largest<T: Comparable>(_ items: [T]) -> T? {
    guard var best = items.first else { return nil }
    for item in items where item > best { best = item }
    return best
}
print(largest([3, 9, 2]) ?? 0)
print(largest(["pear", "apple"]) ?? "")
print(largest([Int]()) == nil)""",
            output="9\npear\ntrue",
            point="<T: Protocol> writes one function for every fitting type.",
        ),
        Slide(
            title="A generic type",
            text="Types can be generic too. Stack<Element> works for any element type, chosen when you make one.",
            code=r"""struct Stack<Element> {
    private var items: [Element] = []
    mutating func push(_ x: Element) { items.append(x) }
    mutating func pop() -> Element? { items.popLast() }
    var isEmpty: Bool { items.isEmpty }
}
var s = Stack<String>()
s.push("a"); s.push("b")
print(s.pop() ?? "", s.pop() ?? "", s.isEmpty)""",
            output="b a true",
            point="Generic types hold any element type, safely.",
        ),
        Slide(
            title="some versus any",
            text="some Shape means 'one particular type that conforms', fixed by the compiler and fast. any Shape is a box that can hold different conforming types, at a small cost.",
            code=r"""protocol Shape { var area: Double { get } }
struct Square: Shape { var side: Double; var area: Double { side * side } }
struct Circle: Shape { var r: Double; var area: Double { 3 * r * r } }
func unitSquare() -> some Shape { Square(side: 1) }
let mixed: [any Shape] = [Square(side: 2), Circle(r: 1)]
print(unitSquare().area, mixed.map(\.area).reduce(0, +))""",
            output="1.0 7.0",
            point="some: one hidden concrete type. any: a box for many.",
        ),
        Slide(
            title="Codable and JSON",
            text="Declaring Codable lets JSONEncoder and JSONDecoder convert a type to and from JSON with no hand-written code.",
            code=r"""import Foundation
struct User: Codable { let name: String; let age: Int }
let encoder = JSONEncoder()
encoder.outputFormatting = .sortedKeys
let json = String(decoding: try! encoder.encode(User(name: "Ada", age: 36)), as: UTF8.self)
print(json)
let back = try! JSONDecoder().decode(User.self, from: Data(#"{"name":"Linus","age":28}"#.utf8))
print(back.name, back.age)""",
            output='{"age":36,"name":"Ada"}\nLinus 28',
            point="Codable: free JSON conversion for your types.",
        ),
        Slide(
            title="async and await",
            text="An async function can pause while it waits, without blocking anything else. Callers write await at each point where a pause may happen.",
            code=r"""func loadName(id: Int) async -> String {
    try? await Task.sleep(for: .milliseconds(10))
    return "user\(id)"
}
let name = await loadName(id: 7)
print(name)""",
            output="user7",
            point="async marks functions that wait; await marks where.",
        ),
        Slide(
            title="Running work in parallel",
            text="async let starts several tasks at once, and awaiting them collects the results. The total wait is the slowest task, not the sum.",
            code=r"""func load(_ x: Int, ms: Int) async -> Int {
    try? await Task.sleep(for: .milliseconds(ms))
    return x * 10
}
async let a = load(1, ms: 30)
async let b = load(2, ms: 10)
let results = await [a, b]
print(results)""",
            output="[10, 20]",
            point="async let: start now, await later, run side by side.",
        ),
        Slide(
            title="Task groups",
            text="A task group runs a dynamic number of child tasks and gathers results as they finish. Results arrive in finishing order, so sort if order matters.",
            code=r"""let squares = await withTaskGroup(of: Int.self) { group in
    for n in 1...4 { group.addTask { n * n } }
    var out: [Int] = []
    for await value in group { out.append(value) }
    return out.sorted()
}
print(squares)""",
            output="[1, 4, 9, 16]",
            point="withTaskGroup for a variable number of parallel tasks.",
        ),
        Slide(
            title="Actors protect shared state",
            text="An actor is like a class whose data only one task can touch at a time. Calls from outside need await, and data races become impossible.",
            code=r"""actor Counter {
    private var value = 0
    func increment() -> Int { value += 1; return value }
}
let counter = Counter()
await withTaskGroup(of: Void.self) { group in
    for _ in 1...100 { group.addTask { _ = await counter.increment() } }
}
print(await counter.increment())""",
            output="101",
            point="Put shared mutable state in an actor.",
        ),
    ),
)
