"""Java Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code` as a
Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="java-basics",
    title="Java Basics",
    language="java",
    blurb="A first Java program, typed variables, var, integer maths, strings, == versus equals, overflow, char, "
    "formatting and parsing.",
    slides=(
        Slide(
            title="Your first program",
            text="Since Java 25 a small program can be just a main method. Older Java wraps it in public class Main with public static void main(String[] args); the body works the same.",
            code=r"""void main() {
    IO.println("Hello, Java!");
}""",
            output="Hello, Java!",
            point="void main() { ... } is a complete Java 25 program.",
        ),
        Slide(
            title="Every variable has a type",
            text="Java is statically typed: each variable is declared with its type, and the compiler refuses to put the wrong kind of value in it.",
            code=r"""void main() {
    int age = 36;
    double price = 9.5;
    boolean ready = true;
    String name = "Ada";
    IO.println(name + " " + age + " " + price + " " + ready);
}""",
            output="Ada 36 9.5 true",
            point="int, double, boolean, String: the everyday types.",
        ),
        Slide(
            title="var infers the type",
            text="Inside a method, var lets the compiler work out the type from the value. The variable is still fixed to that type for good.",
            code=r"""void main() {
    var count = 10;        // int
    var label = "items";   // String
    count += 5;
    IO.println(count + " " + label);
}""",
            output="15 items",
            point="var saves typing, not type safety.",
        ),
        Slide(
            title="Integer division",
            text="Dividing two ints gives an int, throwing the fraction away. Make one side a double to keep it. % gives the remainder.",
            code=r"""void main() {
    IO.println(7 / 2);
    IO.println(7 % 2);
    IO.println(7 / 2.0);
    IO.println((double) 7 / 2);
}""",
            output="3\n1\n3.5\n3.5",
            point="int / int drops the fraction; use a double to keep it.",
        ),
        Slide(
            title="+ with strings",
            text="+ works left to right. Two numbers add first; once a String is involved, everything after it is joined as text.",
            code=r"""void main() {
    IO.println(1 + 2 + "3");
    IO.println("1" + 2 + 3);
    IO.println("1" + (2 + 3));
}""",
            output="33\n123\n15",
            point="Use brackets to add numbers inside a string.",
        ),
        Slide(
            title="final values",
            text="final makes a variable assign-once. Trying to change it later is a compile error, so the reader knows it never changes.",
            code=r"""void main() {
    final int maxTries = 3;
    // maxTries = 4;  would not compile
    IO.println(maxTries * 2);
}""",
            output="6",
            point="Mark values that never change as final.",
        ),
        Slide(
            title="String methods",
            text="A String is an object with many methods. Positions start at 0, and substring(a, b) runs from a up to but not including b.",
            code=r"""void main() {
    String s = "Hello";
    IO.println(s.length());
    IO.println(s.toUpperCase());
    IO.println(s.charAt(1));
    IO.println(s.substring(1, 3));
    IO.println(s.contains("ell"));
}""",
            output="5\nHELLO\ne\nel\ntrue",
            point="Strings count from 0; substring's end is excluded.",
        ),
        Slide(
            title="== versus equals",
            text="For objects such as String, == asks 'the very same object?' while equals asks 'the same text?'. Comparing strings with == is a classic Java bug.",
            code=r"""void main() {
    String a = "hi";
    String b = new String("hi");
    IO.println(a == b);
    IO.println(a.equals(b));
}""",
            output="false\ntrue",
            point="Compare strings with equals, never ==.",
        ),
        Slide(
            title="int overflow",
            text="An int holds about plus or minus 2.1 billion. Going past the top silently wraps around to a large negative number. long holds far more.",
            code=r"""void main() {
    int big = Integer.MAX_VALUE;
    IO.println(big);
    IO.println(big + 1);
    long safe = big + 1L;
    IO.println(safe);
}""",
            output="2147483647\n-2147483648\n2147483648",
            point="int wraps silently; use long for big counts.",
        ),
        Slide(
            title="char is a number",
            text="A char is a single character in single quotes, stored as a number. Arithmetic on it gives an int; cast back to char to get a letter.",
            code=r"""void main() {
    char c = 'A';
    IO.println(c + 1);
    IO.println((char) (c + 1));
    IO.println("A" + 1);
}""",
            output="66\nB\nA1",
            point="'A' is a char (a number); \"A\" is a String.",
        ),
        Slide(
            title="Formatting text",
            text="formatted fills placeholders: %s for any value, %d for whole numbers and %.2f for a decimal to two places.",
            code=r"""void main() {
    String msg = "%s is %d".formatted("Ada", 36);
    IO.println(msg);
    IO.println("%.2f".formatted(Math.PI));
    IO.println("[%5s]".formatted("hi"));
}""",
            output="Ada is 36\n3.14\n[   hi]",
            point="%s, %d, %.2f: placeholders for formatted.",
        ),
        Slide(
            title="Text to numbers and back",
            text="Integer.parseInt and Double.parseDouble read numbers from text. String.valueOf goes the other way.",
            code=r"""void main() {
    int n = Integer.parseInt("42");
    double d = Double.parseDouble("2.5");
    IO.println(n + d);
    IO.println(String.valueOf(7) + 1);
}""",
            output="44.5\n71",
            point="parseInt reads text; valueOf writes it.",
        ),
    ),
)
