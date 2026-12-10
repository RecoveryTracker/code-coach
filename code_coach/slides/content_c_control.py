"""Decisions, Loops and Arrays (C): a passive deck. Every `output` was worked out by hand and tests/test_slides.py
compiles each `code` as C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="c-control",
    title="Decisions, Loops and Arrays",
    language="c",
    blurb="if/else, the = versus == trap, switch fall-through, for, while, do-while, break and continue, arrays, "
    "array length, 2D arrays and nested loops.",
    slides=(
        Slide(
            title="if / else if / else",
            text="The first condition that is true (non-zero) wins, and the rest are skipped.",
            code=r"""#include <stdio.h>

int main(void) {
    int temp = 25;
    if (temp > 30) printf("hot\n");
    else if (temp > 20) printf("warm\n");
    else printf("cold\n");
}""",
            output="warm",
            point="Conditions are checked top to bottom; the first true one runs.",
        ),
        Slide(
            title="= is not ==",
            text="if (x = 5) assigns 5 and then tests it, which is always true. A single missing = is a classic C bug; -Wall warns about it.",
            code=r"""#include <stdio.h>

int main(void) {
    int x = 0;
    if (x = 5) printf("always runs, x is now %d\n", x);
}""",
            output="always runs, x is now 5",
            point="== compares; = assigns. Compile with warnings on.",
        ),
        Slide(
            title="switch falls through",
            text="A switch jumps to the matching case and keeps running into the cases below until a break. Forgetting break is a common bug.",
            code=r"""#include <stdio.h>
int main(void) {
    int n = 2;
    switch (n) {
        case 1: printf("one\n");
        case 2: printf("two\n");
        case 3: printf("three\n"); break;
        default: printf("other\n");
    }
}""",
            output="two\nthree",
            point="End each case with break unless you mean to fall through.",
        ),
        Slide(
            title="The for loop",
            text="for (start; condition; step) is C's counting loop. Declaring i inside the for keeps it local to the loop.",
            code=r"""#include <stdio.h>

int main(void) {
    for (int i = 0; i < 3; i++) {
        printf("i = %d\n", i);
    }
}""",
            output="i = 0\ni = 1\ni = 2",
            point="for (int i = 0; i < n; i++) runs n times.",
        ),
        Slide(
            title="while and do-while",
            text="while checks before each round, so it may run zero times. do-while checks after, so it runs at least once.",
            code=r"""#include <stdio.h>

int main(void) {
    int n = 1;
    while (n < 100) n *= 3;
    printf("%d\n", n);
    int k = 10;
    do { printf("ran with k = %d\n", k); } while (k < 3);
}""",
            output="243\nran with k = 10",
            point="while may run zero times; do-while runs at least once.",
        ),
        Slide(
            title="break and continue",
            text="continue jumps to the next round of the loop; break leaves the loop completely.",
            code=r"""#include <stdio.h>

int main(void) {
    for (int i = 1; i <= 10; i++) {
        if (i % 2 == 0) continue;
        if (i > 7) break;
        printf("%d\n", i);
    }
}""",
            output="1\n3\n5\n7",
            point="continue skips a round; break ends the loop.",
        ),
        Slide(
            title="Arrays",
            text="An array is a fixed row of values of one type. If you give fewer starting values than its size, the rest are zero.",
            code=r"""#include <stdio.h>

int main(void) {
    int a[5] = {1, 2, 3};
    for (int i = 0; i < 5; i++) {
        printf("%d%s", a[i], i < 4 ? " " : "\n");
    }
}""",
            output="1 2 3 0 0",
            point="Missing starting values in an array are zero.",
        ),
        Slide(
            title="How long is an array?",
            text="sizeof on an array gives its total bytes; divide by one element's size to get the count. This only works where the array itself is in scope, not on a pointer.",
            code=r"""#include <stdio.h>

int main(void) {
    int a[] = {4, 8, 15, 16, 23, 42};
    size_t n = sizeof a / sizeof a[0];
    int sum = 0;
    for (size_t i = 0; i < n; i++) sum += a[i];
    printf("%zu %d\n", n, sum);
}""",
            output="6 108",
            point="sizeof a / sizeof a[0] counts an array's elements.",
        ),
        Slide(
            title="No bounds checking",
            text="C does not check array indexes. Writing a[5] in a 5-element array silently corrupts other memory, which is undefined behaviour. Your loop condition is the only guard.",
            code=r"""#include <stdio.h>

int main(void) {
    int a[3] = {10, 20, 30};
    int last = 0;
    for (int i = 0; i < 3; i++) last = a[i];   // i < 3, never i <= 3
    printf("%d\n", last);
}""",
            output="30",
            point="Valid indexes are 0 to n - 1. C will not stop you going further.",
        ),
        Slide(
            title="2D arrays",
            text="An array of arrays makes a grid. grid[row][col] picks one cell, and nested loops visit them all.",
            code=r"""#include <stdio.h>

int main(void) {
    int grid[2][3] = {{1, 2, 3}, {4, 5, 6}};
    int total = 0;
    for (int r = 0; r < 2; r++)
        for (int c = 0; c < 3; c++) total += grid[r][c];
    printf("%d %d\n", grid[1][2], total);
}""",
            output="6 21",
            point="grid[row][col]: rows first, then columns.",
        ),
        Slide(
            title="Nested loops",
            text="An inner loop runs completely for every round of the outer one. %4d keeps the columns lined up.",
            code=r"""#include <stdio.h>

int main(void) {
    for (int i = 1; i <= 3; i++) {
        for (int j = 1; j <= 3; j++) printf("%4d", i * j);
        printf("\n");
    }
}""",
            output="   1   2   3\n   2   4   6\n   3   6   9",
            point="The inner loop finishes all its rounds for each outer round.",
        ),
        Slide(
            title="Putting it together: FizzBuzz",
            text="Multiples of 3 print Fizz, of 5 Buzz, of both FizzBuzz. Test the 15 case first or it is never reached.",
            code=r"""#include <stdio.h>
int main(void) {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) printf("FizzBuzz");
        else if (i % 3 == 0) printf("Fizz");
        else if (i % 5 == 0) printf("Buzz");
        else printf("%d", i);
        printf(i < 15 ? " " : "\n");
    }
}""",
            output="1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz",
            point="Check the most specific case first.",
        ),
    ),
)
