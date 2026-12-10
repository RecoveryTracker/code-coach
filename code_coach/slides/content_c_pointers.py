"""Pointers (C): a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles each `code`
as C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="c-pointers",
    title="Pointers",
    language="c",
    blurb="Addresses and *, swap, pointer arithmetic, arrays versus pointers, NULL, walking arrays, pointers to "
    "pointers, const, strings as pointers and arrays of strings.",
    slides=(
        Slide(
            title="Address and value",
            text="&x is the address of x in memory. A pointer stores an address, and *p follows it to the value there. Changing *p changes x itself.",
            code=r"""#include <stdio.h>

int main(void) {
    int x = 42;
    int *p = &x;
    printf("%d %d\n", x, *p);
    *p = 7;
    printf("%d\n", x);
}""",
            output="42 42\n7",
            point="&x: where x lives. *p: the value where p points.",
        ),
        Slide(
            title="Swap through pointers",
            text="swap gets the addresses of two variables, so it can exchange the values in the caller's own variables.",
            code=r"""#include <stdio.h>
void swap(int *a, int *b) {
    int t = *a; *a = *b; *b = t;
}

int main(void) {
    int x = 1, y = 2;
    swap(&x, &y);
    printf("%d %d\n", x, y);
}""",
            output="2 1",
            point="Pass addresses when a function must change your variables.",
        ),
        Slide(
            title="Pointer arithmetic",
            text="Adding 1 to an int pointer moves it to the next int, not the next byte. p[i] is shorthand for *(p + i).",
            code=r"""#include <stdio.h>

int main(void) {
    int a[] = {10, 20, 30};
    int *p = a;
    printf("%d %d %d\n", *p, *(p + 1), p[2]);
}""",
            output="10 20 30",
            point="p + 1 moves one whole element; p[i] means *(p + i).",
        ),
        Slide(
            title="Arrays are not pointers",
            text="An array's name turns into a pointer to its first element in most expressions, but the array itself is not a pointer. sizeof shows the difference.",
            code=r"""#include <stdio.h>

int main(void) {
    int a[3] = {1, 2, 3};
    int *p = a;
    printf("%zu %zu\n", sizeof a, sizeof p);
}""",
            output="12 8",
            point="sizeof an array: all its bytes. sizeof a pointer: just the address.",
        ),
        Slide(
            title="NULL",
            text="NULL is a pointer to nothing. Following it crashes the program, so check any pointer that may be NULL before using it.",
            code=r"""#include <stdio.h>

int main(void) {
    int *p = NULL;
    if (p == NULL) printf("no target\n");
    else printf("%d\n", *p);
}""",
            output="no target",
            point="Check for NULL before following a pointer.",
        ),
        Slide(
            title="Walking an array",
            text="A pointer can step through an array from start to end. a + 3 is one past the last element: fine to compare with, never to read.",
            code=r"""#include <stdio.h>

int main(void) {
    int a[] = {10, 20, 30};
    int sum = 0;
    for (int *p = a; p < a + 3; p++) sum += *p;
    printf("%d\n", sum);
}""",
            output="60",
            point="One-past-the-end is a valid stopping point, not a valid read.",
        ),
        Slide(
            title="Pointer to a pointer",
            text="A pointer is a variable too, so it has an address. int ** points to an int pointer; following it twice reaches the int.",
            code=r"""#include <stdio.h>

int main(void) {
    int x = 5;
    int *p = &x;
    int **pp = &p;
    **pp = 9;
    printf("%d\n", x);
}""",
            output="9",
            point="Each * follows one more link.",
        ),
        Slide(
            title="const and pointers",
            text="const int *p means 'the int cannot be changed through p', though p may point elsewhere. int *const q means q itself cannot move.",
            code=r"""#include <stdio.h>

int main(void) {
    int a = 1, b = 2;
    const int *p = &a;
    p = &b;          // fine: p moves
    // *p = 5;       would not compile
    printf("%d\n", *p);
}""",
            output="2",
            point="Read const right to left: const int * is 'pointer to const int'.",
        ),
        Slide(
            title="Strings are char pointers",
            text="A string literal is an array of chars ending in an invisible '\\0', the zero byte that marks the end. A char pointer points at its first character.",
            code=r"""#include <stdio.h>

int main(void) {
    const char *s = "hi";
    printf("%c %c %d\n", s[0], *(s + 1), s[2]);
}""",
            output="h i 0",
            point="C strings end with a zero byte, '\\0'.",
        ),
        Slide(
            title="Subtracting pointers",
            text="Subtracting two pointers into the same array gives how many elements apart they are. Here: the position of the space.",
            code=r"""#include <stdio.h>
#include <string.h>

int main(void) {
    const char *s = "hello world";
    const char *space = strchr(s, ' ');
    printf("%td\n", space - s);
}""",
            output="5",
            point="p - q counts elements between two pointers into one array.",
        ),
        Slide(
            title="void pointers",
            text="void * is a pointer to anything. It cannot be followed until it is converted back to a real type. malloc and qsort use it to work with any type.",
            code=r"""#include <stdio.h>

int main(void) {
    double d = 2.5;
    void *v = &d;
    double *dp = v;
    printf("%.1f\n", *dp * 2);
}""",
            output="5.0",
            point="void * holds any address; convert it back before use.",
        ),
        Slide(
            title="Arrays of strings",
            text="An array of char pointers holds a list of strings, each its own length.",
            code=r"""#include <stdio.h>
#include <string.h>

int main(void) {
    const char *names[] = {"Ada", "Linus", "Grace"};
    for (int i = 0; i < 3; i++)
        printf("%s has %zu letters\n", names[i], strlen(names[i]));
}""",
            output="Ada has 3 letters\nLinus has 5 letters\nGrace has 5 letters",
            point="const char *names[] is a list of strings.",
        ),
    ),
)
