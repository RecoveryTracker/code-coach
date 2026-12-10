"""Decisions and Loops (Java): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` as a Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="java-control",
    title="Decisions and Loops",
    language="java",
    blurb="if/else, the ternary, switch expressions, for, for-each, while, do-while, break and continue, labels and arrays.",
    slides=(
        Slide(
            title="if / else if / else",
            text="Java checks each condition in order and runs the first block whose condition is true. The condition must be a real boolean: 0 or an empty string will not do.",
            code=r"""void main() {
    int temp = 25;
    if (temp > 30) {
        IO.println("hot");
    } else if (temp > 20) {
        IO.println("warm");
    } else {
        IO.println("cold");
    }
}""",
            output="warm",
            point="Conditions must be boolean; there is no truthiness in Java.",
        ),
        Slide(
            title="The ternary operator",
            text="condition ? a : b picks one of two values. It suits small either-or choices inside an expression.",
            code=r"""void main() {
    int n = 7;
    String kind = n % 2 == 0 ? "even" : "odd";
    IO.println(n + " is " + kind);
}""",
            output="7 is odd",
            point="cond ? a : b chooses a value.",
        ),
        Slide(
            title="switch expressions",
            text="Modern switch uses -> arrows and produces a value. There is no fall-through, a case can list several labels, and default covers the rest.",
            code=r"""void main() {
    String day = "SAT";
    int hours = switch (day) {
        case "SAT", "SUN" -> 0;
        case "FRI" -> 6;
        default -> 8;
    };
    IO.println(hours);
}""",
            output="0",
            point="Arrow-style switch: no fall-through, and it returns a value.",
        ),
        Slide(
            title="The counting for loop",
            text="for (start; keep going while; step) is Java's classic loop. The counter i exists only inside the loop.",
            code=r"""void main() {
    for (int i = 0; i < 3; i++) {
        IO.println("i = " + i);
    }
}""",
            output="i = 0\ni = 1\ni = 2",
            point="for (int i = 0; i < n; i++) runs n times.",
        ),
        Slide(
            title="for-each",
            text="for (Type x : collection) visits every item, with no index to get wrong. Use it whenever you do not need the position.",
            code=r"""void main() {
    int[] scores = {70, 85, 92};
    int total = 0;
    for (int s : scores) {
        total += s;
    }
    IO.println(total + " " + total / scores.length);
}""",
            output="247 82",
            point="Prefer for-each when you only need the items.",
        ),
        Slide(
            title="while",
            text="while repeats as long as its condition is true, checking before each round. Use it when you do not know in advance how many rounds there will be.",
            code=r"""void main() {
    int n = 1;
    while (n < 100) {
        n *= 3;
    }
    IO.println(n);
}""",
            output="243",
            point="while: repeat until the condition turns false.",
        ),
        Slide(
            title="do-while runs at least once",
            text="do { ... } while (cond) checks after each round, so the body always runs once, even if the condition starts false.",
            code=r"""void main() {
    int tries = 10;
    do {
        IO.println("try " + tries);
        tries++;
    } while (tries < 3);
}""",
            output="try 10",
            point="do-while checks at the end: one run is guaranteed.",
        ),
        Slide(
            title="break and continue",
            text="continue skips to the next round; break leaves the loop completely.",
            code=r"""void main() {
    var sb = new StringBuilder();
    for (int i = 1; i <= 10; i++) {
        if (i % 2 == 0) continue;
        if (i > 7) break;
        sb.append(i).append(' ');
    }
    IO.println(sb.toString().trim());
}""",
            output="1 3 5 7",
            point="continue: next round. break: leave the loop.",
        ),
        Slide(
            title="Leaving nested loops",
            text="A plain break leaves only the innermost loop. Label the outer loop and break outer stops both at once.",
            code=r"""void main() {
    outer:
    for (int i = 1; i <= 3; i++) {
        for (int j = 1; j <= 3; j++) {
            if (i * j == 4) { IO.println(i + "," + j); break outer; }
        }
    }
}""",
            output="2,2",
            point="break label; exits several loops at once.",
        ),
        Slide(
            title="Arrays",
            text="An array has a fixed length set when it is made. New int arrays are filled with 0. Arrays.toString prints the contents; printing the array directly does not.",
            code=r"""void main() {
    int[] a = new int[3];
    a[0] = 5;
    IO.println(Arrays.toString(a));
    IO.println(a.length);
}""",
            output="[5, 0, 0]\n3",
            point="Arrays have a fixed length; print them with Arrays.toString.",
        ),
        Slide(
            title="Out of bounds",
            text="Reading past the end of an array throws an exception that names the bad index and the real length. Valid indexes run from 0 to length - 1.",
            code=r"""void main() {
    int[] a = {1, 2, 3};
    try {
        IO.println(a[3]);
    } catch (ArrayIndexOutOfBoundsException e) {
        IO.println(e.getMessage());
    }
}""",
            output="Index 3 out of bounds for length 3",
            point="Valid indexes: 0 to length - 1.",
        ),
        Slide(
            title="Putting it together: FizzBuzz",
            text="Multiples of 3 say Fizz, of 5 say Buzz, of both say FizzBuzz. Test the 15 case first, or it is never reached.",
            code=r"""void main() {
    var out = new StringJoiner(" ");
    for (int i = 1; i <= 15; i++) {
        out.add(i % 15 == 0 ? "FizzBuzz"
              : i % 3 == 0 ? "Fizz"
              : i % 5 == 0 ? "Buzz"
              : String.valueOf(i));
    }
    IO.println(out);
}""",
            output="1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz",
            point="Check the most specific case first.",
        ),
    ),
)
