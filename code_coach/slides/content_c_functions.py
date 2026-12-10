"""Functions (C): a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles each
`code` as C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="c-functions",
    title="Functions",
    language="c",
    blurb="Defining and declaring functions, pass-by-value, arrays as parameters, static locals, recursion, several "
    "results through pointers, function pointers, qsort, macros and const.",
    slides=(
        Slide(
            title="Defining a function",
            text="A function names its return type, its name and its typed parameters. void means it returns nothing.",
            code=r"""#include <stdio.h>

int square(int n) {
    return n * n;
}

int main(void) {
    printf("%d\n", square(5));
}""",
            output="25",
            point="type name(type param) { ... return value; }",
        ),
        Slide(
            title="Declare before you use",
            text="C reads top to bottom, so a function must be declared before it is called. A prototype, its first line ending in a semicolon, promises the full definition comes later.",
            code=r"""#include <stdio.h>

int add(int a, int b);   // prototype

int main(void) {
    printf("%d\n", add(2, 3));
}

int add(int a, int b) { return a + b; }""",
            output="5",
            point="Prototypes let you call a function defined further down.",
        ),
        Slide(
            title="Arguments are copies",
            text="C passes every argument by value: the function gets a copy. To change the caller's variable, pass its address and change what the pointer points to.",
            code=r"""#include <stdio.h>

void bump(int n) { n++; }
void bump_ptr(int *n) { (*n)++; }

int main(void) {
    int a = 1, b = 1;
    bump(a); bump_ptr(&b);
    printf("%d %d\n", a, b);
}""",
            output="1 2",
            point="To let a function change your variable, pass &variable.",
        ),
        Slide(
            title="Arrays are passed as pointers",
            text="An array argument arrives as a pointer to its first element, so the function changes the caller's array. It cannot know the length, so pass that too.",
            code=r"""#include <stdio.h>
void fill_squares(int a[], int n) {
    for (int i = 0; i < n; i++) a[i] = i * i;
}

int main(void) {
    int a[3];
    fill_squares(a, 3);
    printf("%d %d %d\n", a[0], a[1], a[2]);
}""",
            output="0 1 4",
            point="Always pass an array's length alongside it.",
        ),
        Slide(
            title="static local variables",
            text="A static local keeps its value between calls instead of starting afresh. It is set up only once.",
            code=r"""#include <stdio.h>
int next_id(void) {
    static int id = 0;
    return ++id;
}

int main(void) {
    int a = next_id(), b = next_id(), c = next_id();
    printf("%d %d %d\n", a, b, c);
}""",
            output="1 2 3",
            point="static inside a function: remembered between calls.",
        ),
        Slide(
            title="Recursion",
            text="A function may call itself on a smaller problem until it reaches a base case. long long is big enough for 20 factorial; an int would overflow.",
            code=r"""#include <stdio.h>

long long fact(int n) {
    return n <= 1 ? 1 : n * fact(n - 1);
}

int main(void) {
    printf("%lld\n", fact(20));
}""",
            output="2432902008176640000",
            point="Every recursive function needs a base case.",
        ),
        Slide(
            title="Several results",
            text="A C function returns one value. To hand back more, the caller passes pointers to its own variables, which the function fills in.",
            code=r"""#include <stdio.h>

void divmod(int a, int b, int *q, int *r) {
    *q = a / b;
    *r = a % b;
}

int main(void) {
    int q, r; divmod(17, 5, &q, &r); printf("%d %d\n", q, r);
}""",
            output="3 2",
            point="Output parameters: pointers the function writes through.",
        ),
        Slide(
            title="Function pointers",
            text="A function's name can be stored in a pointer and called later. That lets you pass behaviour to other functions.",
            code=r"""#include <stdio.h>

int add(int a, int b) { return a + b; }
int mul(int a, int b) { return a * b; }
int apply(int (*op)(int, int), int x, int y) { return op(x, y); }

int main(void) {
    printf("%d %d\n", apply(mul, 3, 4), apply(add, 3, 4));
}""",
            output="12 7",
            point="int (*op)(int, int) is a pointer to such a function.",
        ),
        Slide(
            title="qsort takes a comparator",
            text="The standard qsort sorts any array, using your function to compare two items: negative, zero or positive. Comparing beats subtracting, which can overflow.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int cmp(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}
int main(void) {
    int a[] = {5, 2, 9, 1}; qsort(a, 4, sizeof a[0], cmp);
    printf("%d %d %d %d\n", a[0], a[1], a[2], a[3]);
}""",
            output="1 2 5 9",
            point="qsort(array, count, size, compare) sorts anything.",
        ),
        Slide(
            title="Macros are text",
            text="#define replaces text before compiling, without understanding it. SQUARE(1 + 2) becomes 1 + 2 * 1 + 2. Bracket every parameter and the whole result.",
            code=r"""#include <stdio.h>

#define SQUARE(x) x * x
#define SQ(x) ((x) * (x))

int main(void) {
    printf("%d %d\n", SQUARE(1 + 2), SQ(1 + 2));
}""",
            output="5 9",
            point="Bracket macro parameters, or prefer a real function.",
        ),
        Slide(
            title="const parameters",
            text="A const pointer parameter promises the function will only read through it. The compiler holds it to that, and callers can pass read-only data safely.",
            code=r"""#include <stdio.h>

int count_char(const char *s, char c) {
    int n = 0;
    for (; *s; s++) if (*s == c) n++;
    return n;
}

int main(void) { printf("%d\n", count_char("mississippi", 's')); }""",
            output="4",
            point="Mark pointer parameters const when you only read them.",
        ),
        Slide(
            title="Variables in scope",
            text="A variable declared inside braces exists only there. A local with the same name as a global hides it inside that block.",
            code=r"""#include <stdio.h>

int count = 10;   // global

int main(void) {
    int count = 1;   // hides the global here
    { int count = 2; printf("%d ", count); }
    printf("%d\n", count);
}""",
            output="2 1",
            point="Keep variables local; avoid reusing global names.",
        ),
    ),
)
