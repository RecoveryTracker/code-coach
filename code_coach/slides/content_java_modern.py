"""Modern Java: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code` as
a Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="java-modern",
    title="Modern Java",
    language="java",
    blurb="Sealed types, pattern matching in switch and instanceof, record patterns, lambdas, generics, defensive "
    "copies, text blocks, stream rules and virtual threads.",
    slides=(
        Slide(
            title="Sealed types and switch",
            text="A sealed interface lists every class allowed to implement it. A switch over it then needs no default: the compiler knows all cases, and complains if one is missing.",
            code=r"""sealed interface Shape permits Circle, Rect {}
record Circle(double r) implements Shape {}
record Rect(double w, double h) implements Shape {}
double area(Shape s) {
    return switch (s) {
        case Circle c -> Math.PI * c.r() * c.r();
        case Rect r -> r.w() * r.h();
    };
}
void main() { IO.println(area(new Rect(2, 3))); }""",
            output="6.0",
            point="sealed + switch: the compiler checks every case is handled.",
        ),
        Slide(
            title="instanceof patterns",
            text="instanceof can test a type and name the result in one step, ready to use. No separate cast is needed.",
            code=r"""void main() {
    Object o = "hello";
    if (o instanceof String s && s.length() > 3) {
        IO.println(s.toUpperCase());
    }
}""",
            output="HELLO",
            point="if (x instanceof Type name) tests and casts at once.",
        ),
        Slide(
            title="Record patterns",
            text="A record pattern takes a record apart into its fields as it matches. It works in instanceof and in switch.",
            code=r"""record Point(int x, int y) {}
void main() {
    Object o = new Point(3, 4);
    if (o instanceof Point(int x, int y)) {
        IO.println(x + y);
    }
}""",
            output="7",
            point="Point(int x, int y) matches and unpacks in one step.",
        ),
        Slide(
            title="switch with guards",
            text="A switch can match on types, and when adds an extra condition to a case. Cases are checked top to bottom.",
            code=r"""String describe(Object o) {
    return switch (o) {
        case Integer i when i > 100 -> "big int";
        case Integer i -> "int " + i;
        case String s -> "text";
        default -> "other";
    };
}
void main() { IO.println(describe(500) + ", " + describe(5) + ", " + describe("x") + ", " + describe(2.0)); }""",
            output="big int, int 5, text, other",
            point="case Type x when condition -> narrows a case.",
        ),
        Slide(
            title="Lambdas and functions",
            text="A lambda is a short function value. Interfaces such as Function and Predicate give them types, and helpers like andThen and negate combine them.",
            code=r"""void main() {
    Function<Integer, Integer> twice = n -> n * 2;
    IO.println(twice.andThen(n -> n + 1).apply(5));
    Predicate<String> isEmpty = String::isEmpty;
    IO.println(isEmpty.negate().test(""));
}""",
            output="11\nfalse",
            point="Lambdas are values: store, pass and combine them.",
        ),
        Slide(
            title="Generic methods",
            text="A type parameter with a bound, such as T extends Comparable<T>, lets one method work on any type that can be compared.",
            code=r"""<T extends Comparable<T>> T maxOf(List<T> xs) {
    T best = xs.get(0);
    for (T x : xs) if (x.compareTo(best) > 0) best = x;
    return best;
}
void main() {
    IO.println(maxOf(List.of(3, 9, 2)));
    IO.println(maxOf(List.of("pear", "apple")));
}""",
            output="9\npear",
            point="<T extends Comparable<T>>: any type that can be ordered.",
        ),
        Slide(
            title="Defensive copies",
            text="A record holding a mutable list can still be changed through that list. Copying it with List.copyOf in the constructor makes the record truly unchangeable.",
            code=r"""record Team(List<String> members) {
    Team { members = List.copyOf(members); }
}
void main() {
    var names = new ArrayList<>(List.of("Ada"));
    var team = new Team(names);
    names.add("Eve");
    IO.println(team.members());
}""",
            output="[Ada]",
            point="Copy mutable inputs, or your 'immutable' object is not.",
        ),
        Slide(
            title="Counting with streams",
            text="groupingBy with counting tallies items by a key in one pipeline. Passing TreeMap::new keeps the result sorted.",
            code=r"""void main() {
    var words = List.of("apple", "avocado", "banana");
    var byFirst = words.stream().collect(Collectors.groupingBy(
        w -> w.substring(0, 1), TreeMap::new, Collectors.counting()));
    IO.println(byFirst);
}""",
            output="{a=2, b=1}",
            point="groupingBy(key, counting()) tallies in one step.",
        ),
        Slide(
            title="Text blocks",
            text="Triple quotes start a multi-line string. The indentation shared by every line, measured from the closing quotes, is removed, and the rest is kept.",
            code=r'''void main() {
    String poem = """
        Roses are red,
          violets are blue
        """;
    IO.print(poem);
}''',
            output="Roses are red,\n  violets are blue",
            point="Text blocks keep relative indentation and line breaks.",
        ),
        Slide(
            title="A stream is used once",
            text="A stream is a one-shot pipeline, not a collection. Once a terminal step such as count has run, using it again throws.",
            code=r"""void main() {
    var s = Stream.of(1, 2, 3);
    IO.println(s.count());
    try {
        s.count();
    } catch (IllegalStateException e) {
        IO.println(e.getMessage());
    }
}""",
            output="3\nstream has already been operated upon or closed",
            point="Keep the list; make a new stream each time.",
        ),
        Slide(
            title="Virtual threads",
            text="Virtual threads are cheap enough to start one per task, even thousands. Each submit returns a Future, whose get waits for the answer.",
            code=r"""void main() throws Exception {
    try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
        var futures = IntStream.range(1, 4)
            .mapToObj(i -> pool.submit(() -> i * i))
            .toList();
        for (var f : futures) IO.println(f.get());
    }
}""",
            output="1\n4\n9",
            point="One virtual thread per task: simple code that scales.",
        ),
        Slide(
            title="Immutable by default",
            text="Senior Java leans on final fields, records and List.of. Values that cannot change can be shared between threads and methods without fear.",
            code=r"""record Money(long cents) {
    Money plus(Money other) { return new Money(cents + other.cents); }
}
void main() {
    var a = new Money(250);
    var b = a.plus(new Money(100));
    IO.println(a + " " + b);
}""",
            output="Money[cents=250] Money[cents=350]",
            point="Return new values instead of changing old ones.",
        ),
    ),
)
