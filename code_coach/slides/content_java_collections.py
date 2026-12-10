"""Collections and Streams (Java): a passive deck. Every `output` was worked out by hand and tests/test_slides.py
runs each `code` as a Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="java-collections",
    title="Collections and Streams",
    language="java",
    blurb="ArrayList, immutable List.of, boxing traps, Map and merge, map ordering, Set, sorting with Comparator, "
    "streams, grouping and removeIf.",
    slides=(
        Slide(
            title="ArrayList",
            text="An ArrayList is a list that grows as you add to it. The type in angle brackets says what it holds. add(i, x) inserts at a position.",
            code=r"""void main() {
    var names = new ArrayList<String>();
    names.add("Ada");
    names.add("Linus");
    names.add(0, "Grace");
    IO.println(names);
    IO.println(names.get(1) + " " + names.size());
}""",
            output="[Grace, Ada, Linus]\nAda 3",
            point="ArrayList<T>: a growable list of T.",
        ),
        Slide(
            title="List.of cannot change",
            text="List.of makes a list that cannot be changed. Trying to add to it throws, which protects data you hand to other code.",
            code=r"""void main() {
    var fixed = List.of(1, 2, 3);
    try {
        fixed.add(4);
    } catch (UnsupportedOperationException e) {
        IO.println("cannot change");
    }
    IO.println(fixed);
}""",
            output="cannot change\n[1, 2, 3]",
            point="List.of is immutable; copy into new ArrayList<>(...) to edit.",
        ),
        Slide(
            title="Boxed numbers and ==",
            text="Collections hold objects, so int is boxed into Integer. Java reuses boxes for small numbers only, so == on Integers works for 127 and fails for 1000.",
            code=r"""void main() {
    Integer a = 127, b = 127;
    Integer c = 1000, d = 1000;
    IO.println(a == b);
    IO.println(c == d);
    IO.println(c.equals(d));
}""",
            output="true\nfalse\ntrue",
            point="Compare Integer objects with equals, never ==.",
        ),
        Slide(
            title="remove(index) or remove(value)",
            text="On a List<Integer>, remove(1) removes position 1, not the value 1. Wrap the value as an Integer to remove by value.",
            code=r"""void main() {
    var xs = new ArrayList<>(List.of(10, 20, 30));
    xs.remove(1);
    IO.println(xs);
    xs.remove(Integer.valueOf(10));
    IO.println(xs);
}""",
            output="[10, 30]\n[30]",
            point="remove(int) is by index; remove(Integer) is by value.",
        ),
        Slide(
            title="Map",
            text="A Map stores keys with values. get returns null for a missing key, so getOrDefault is often safer.",
            code=r"""void main() {
    var ages = new HashMap<String, Integer>();
    ages.put("Ada", 36);
    ages.put("Linus", 28);
    IO.println(ages.get("Ada"));
    IO.println(ages.get("Bob"));
    IO.println(ages.getOrDefault("Bob", 0));
    IO.println(ages.containsKey("Linus"));
}""",
            output="36\nnull\n0\ntrue",
            point="get gives null when missing; getOrDefault gives your default.",
        ),
        Slide(
            title="Counting with merge",
            text="merge(key, 1, Integer::sum) puts 1 for a new key, or adds 1 to the existing count. A TreeMap keeps its keys sorted.",
            code=r"""void main() {
    var counts = new TreeMap<String, Integer>();
    for (String w : "the cat the hat".split(" ")) {
        counts.merge(w, 1, Integer::sum);
    }
    IO.println(counts);
}""",
            output="{cat=1, hat=1, the=2}",
            point="merge is the one-line way to count.",
        ),
        Slide(
            title="Which map keeps order?",
            text="HashMap promises no order at all. LinkedHashMap keeps the order keys were added, and TreeMap keeps them sorted.",
            code=r"""void main() {
    var m = new LinkedHashMap<String, Integer>();
    m.put("b", 2);
    m.put("a", 1);
    for (var e : m.entrySet()) {
        IO.println(e.getKey() + "=" + e.getValue());
    }
    IO.println(new TreeMap<>(m));
}""",
            output="b=2\na=1\n{a=1, b=2}",
            point="Order matters? LinkedHashMap (added) or TreeMap (sorted).",
        ),
        Slide(
            title="Set",
            text="A Set holds each value once. contains is fast however large the set. A TreeSet also keeps its values sorted.",
            code=r"""void main() {
    var seen = new TreeSet<>(List.of(3, 1, 3, 2));
    IO.println(seen);
    IO.println(seen.contains(2));
    IO.println(seen.add(1));
}""",
            output="[1, 2, 3]\ntrue\nfalse",
            point="Sets drop duplicates; add returns false for a repeat.",
        ),
        Slide(
            title="Sorting with Comparator",
            text="sort with no argument uses the natural order. A Comparator chooses another order, such as by length. The sort is stable: ties keep their order.",
            code=r"""void main() {
    var words = new ArrayList<>(List.of("pear", "fig", "apple"));
    Collections.sort(words);
    IO.println(words);
    words.sort(Comparator.comparing(String::length));
    IO.println(words);
    words.sort(Comparator.comparing(String::length).reversed());
    IO.println(words);
}""",
            output="[apple, fig, pear]\n[fig, pear, apple]\n[apple, pear, fig]",
            point="Comparator.comparing(key) sorts by any key.",
        ),
        Slide(
            title="Streams: filter and map",
            text="A stream is a pipeline over a collection. filter keeps items, map transforms them, and toList collects the result. The original list is untouched.",
            code=r"""void main() {
    var nums = List.of(1, 2, 3, 4, 5, 6);
    var evenSquares = nums.stream()
        .filter(n -> n % 2 == 0)
        .map(n -> n * n)
        .toList();
    IO.println(evenSquares);
}""",
            output="[4, 16, 36]",
            point="stream().filter().map().toList(): a readable pipeline.",
        ),
        Slide(
            title="Streams: summing and grouping",
            text="mapToInt gives number streams with sum and average. Collectors.groupingBy sorts items into buckets by a key.",
            code=r"""void main() {
    var names = List.of("Ada", "Linus", "Grace");
    IO.println(names.stream().mapToInt(String::length).sum());
    var byLen = names.stream().collect(
        Collectors.groupingBy(String::length, TreeMap::new, Collectors.toList()));
    IO.println(byLen);
}""",
            output="13\n{3=[Ada], 5=[Linus, Grace]}",
            point="groupingBy turns a list into a map of lists.",
        ),
        Slide(
            title="Do not remove while looping",
            text="Removing from a list inside a for-each loop over it throws ConcurrentModificationException. removeIf does the job safely in one call.",
            code=r"""void main() {
    var xs = new ArrayList<>(List.of(1, 2, 3, 4));
    try {
        for (int x : xs) if (x == 2) xs.remove(Integer.valueOf(x));
    } catch (ConcurrentModificationException e) { IO.println("CME"); }
    var ys = new ArrayList<>(List.of(1, 2, 3, 4));
    ys.removeIf(x -> x % 2 == 0);
    IO.println(ys);
}""",
            output="CME\n[1, 3]",
            point="Use removeIf, not remove inside a for-each.",
        ),
    ),
)
