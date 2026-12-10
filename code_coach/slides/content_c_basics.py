"""C Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles each `code` as
C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="c-basics",
    title="C Basics",
    language="c",
    blurb="A first C program, printf and its format codes, integer maths, sizes of types, unsigned wrap-around, char, "
    "const, truth values, ++ and conversions.",
    slides=(
        Slide(
            title="Your first program",
            text="#include brings in the declarations for printf. Every C program starts in main, and \\n ends the line: printf does not add one for you.",
            code=r"""#include <stdio.h>

int main(void) {
    printf("Hello, C!\n");
    return 0;
}""",
            output="Hello, C!",
            point="main is where it starts; printf needs an explicit \\n.",
        ),
        Slide(
            title="Variables and printf",
            text="Each variable has a type. printf fills its % codes in order: %d for an int, %f for a double (.1 for one decimal place), %c for a char, %s for text.",
            code=r"""#include <stdio.h>

int main(void) {
    int age = 36;
    double price = 9.5;
    char grade = 'A';
    printf("%d %.1f %c %s\n", age, price, grade, "ok");
}""",
            output="36 9.5 A ok",
            point="The % code must match the value's type.",
        ),
        Slide(
            title="Widths and padding",
            text="A number between % and the letter sets a minimum width. A minus pads on the right instead, and a leading 0 pads with zeros.",
            code=r"""#include <stdio.h>

int main(void) {
    printf("[%5d]\n", 42);
    printf("[%-5d]\n", 42);
    printf("[%05d]\n", 42);
}""",
            output="[   42]\n[42   ]\n[00042]",
            point="%5d pads to width 5; %-5d left-aligns; %05d zero-fills.",
        ),
        Slide(
            title="Integer division",
            text="Dividing two ints throws the fraction away. Make one side a double to keep it, and note that converting after the division is already too late.",
            code=r"""#include <stdio.h>

int main(void) {
    printf("%d %d\n", 7 / 2, 7 % 2);
    printf("%.1f\n", 7 / 2.0);
    printf("%.1f\n", (double)(7 / 2));
}""",
            output="3 1\n3.5\n3.0",
            point="int / int is an int; convert BEFORE dividing.",
        ),
        Slide(
            title="Types have sizes",
            text="sizeof gives a type's size in bytes. A char is always 1. On today's common systems an int is 4 bytes and a double is 8, but C only guarantees minimums.",
            code=r"""#include <stdio.h>

int main(void) {
    printf("%zu %zu %zu\n", sizeof(char), sizeof(int), sizeof(double));
}""",
            output="1 4 8",
            point="sizeof(type) is its size in bytes; %zu prints it.",
        ),
        Slide(
            title="unsigned wraps around",
            text="An unsigned int has no negatives: going below zero wraps to the largest value. Signed overflow is worse: it is undefined behaviour, so anything may happen.",
            code=r"""#include <stdio.h>

int main(void) {
    unsigned int u = 0;
    u = u - 1;
    printf("%u\n", u);
}""",
            output="4294967295",
            point="unsigned wraps; signed overflow is undefined. Avoid both.",
        ),
        Slide(
            title="char is a small number",
            text="A char holds a character code. Printed with %c it is a letter, with %d its number, and arithmetic moves through the alphabet.",
            code=r"""#include <stdio.h>

int main(void) {
    char c = 'A';
    printf("%c %d %c\n", c, c, c + 2);
}""",
            output="A 65 C",
            point="'A' is the number 65 wearing a letter's clothes.",
        ),
        Slide(
            title="const",
            text="const makes a variable read-only: assigning to it later is a compile error. Use it for values that should never change.",
            code=r"""#include <stdio.h>

int main(void) {
    const double PI = 3.14159;
    // PI = 3;  would not compile
    printf("%.2f\n", PI * 2 * 2);
}""",
            output="12.57",
            point="const turns an accidental change into a compile error.",
        ),
        Slide(
            title="True and false",
            text="In C, 0 is false and every other number is true. Comparisons give 1 or 0. stdbool.h adds bool, true and false as friendlier names.",
            code=r"""#include <stdio.h>
#include <stdbool.h>

int main(void) {
    bool ready = 5 > 3;
    printf("%d %d\n", ready, !ready);
    int x = 10;
    if (x) printf("nonzero is true\n");
}""",
            output="1 0\nnonzero is true",
            point="0 is false; anything else is true.",
        ),
        Slide(
            title="i++ versus ++i",
            text="Both add one. i++ gives the old value and then adds; ++i adds and then gives the new value.",
            code=r"""#include <stdio.h>

int main(void) {
    int i = 5;
    int a = i++;
    int b = ++i;
    printf("%d %d %d\n", a, b, i);
}""",
            output="5 7 7",
            point="i++ uses then adds; ++i adds then uses.",
        ),
        Slide(
            title="Silent conversions",
            text="C converts between number types without asking. A double stored in an int loses its fraction, and 1 / 3 is int division before it ever reaches the double.",
            code=r"""#include <stdio.h>

int main(void) {
    int n = 3.99;
    double d = 1 / 3;
    printf("%d %.3f %.3f\n", n, d, 1.0 / 3);
}""",
            output="3 0.000 0.333",
            point="Turn on warnings (-Wall): they flag many silent conversions.",
        ),
        Slide(
            title="The maths library",
            text="math.h has sqrt, pow, floor and more, all working on doubles. On many systems you link it with -lm when compiling.",
            code=r"""#include <stdio.h>
#include <math.h>

int main(void) {
    printf("%.4f %.0f %.0f\n", sqrt(2.0), pow(2, 10), floor(-2.5));
}""",
            output="1.4142 1024 -3",
            point="#include <math.h> and compile with -lm.",
        ),
    ),
)
