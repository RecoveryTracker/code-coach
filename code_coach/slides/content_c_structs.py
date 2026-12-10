"""Structs and Systems C: a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles
each `code` as C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="c-structs",
    title="Structs and Systems C",
    language="c",
    blurb="struct, typedef and designated initialisers, copying, ->, enums, bit flags and shifts, a linked list, "
    "padding, overflow checks and a small stack type.",
    slides=(
        Slide(
            title="struct groups fields",
            text="A struct bundles related values under one name. The dot reaches each field.",
            code=r"""#include <stdio.h>

struct Point { int x; int y; };

int main(void) {
    struct Point p = {3, 4};
    printf("%d\n", p.x + p.y);
}""",
            output="7",
            point="struct: several named fields in one value.",
        ),
        Slide(
            title="typedef and named fields",
            text="typedef gives the type a short name. Designated initialisers, .field = value, say which value goes where and stay correct if fields are reordered.",
            code=r"""#include <stdio.h>

typedef struct { const char *name; int age; } User;

int main(void) {
    User u = {.name = "Ada", .age = 36};
    printf("%s %d\n", u.name, u.age);
}""",
            output="Ada 36",
            point="Initialise structs with .field = value.",
        ),
        Slide(
            title="Structs are copied",
            text="Assigning a struct copies every field. Changing the copy leaves the original alone, unlike pointers.",
            code=r"""#include <stdio.h>
typedef struct { const char *name; int age; } User;
int main(void) {
    User a = {"Ada", 36};
    User b = a;
    b.age = 99;
    printf("%d %d\n", a.age, b.age);
}""",
            output="36 99",
            point="= on a struct copies it field by field.",
        ),
        Slide(
            title="Pointers to structs: ->",
            text="To let a function change a struct, pass its address. p->field is shorthand for (*p).field.",
            code=r"""#include <stdio.h>
typedef struct { const char *name; int age; } User;
void birthday(User *u) { u->age++; }
int main(void) {
    User ada = {"Ada", 36};
    birthday(&ada);
    printf("%s is %d\n", ada.name, ada.age);
}""",
            output="Ada is 37",
            point="p->field follows the pointer, then picks the field.",
        ),
        Slide(
            title="enum names numbers",
            text="An enum gives names to integer constants, starting from 0. Switching on an enum reads far better than switching on magic numbers.",
            code=r"""#include <stdio.h>
enum Color { RED, GREEN, BLUE };
const char *name(enum Color c) {
    switch (c) { case RED: return "red"; case GREEN: return "green"; default: return "blue"; }
}
int main(void) {
    printf("%d %d %s\n", GREEN, BLUE, name(GREEN));
}""",
            output="1 2 green",
            point="enum replaces magic numbers with names.",
        ),
        Slide(
            title="Bit flags",
            text="Each power of two is one bit, so several yes/no flags fit in one int. | sets a flag, & tests one, and & ~ clears one.",
            code=r"""#include <stdio.h>
enum { READ = 1, WRITE = 2, EXEC = 4 };
int main(void) {
    int perms = READ | WRITE;
    printf("%d %d %d\n", perms, (perms & WRITE) != 0, (perms & EXEC) != 0);
    perms &= ~WRITE;
    printf("%d\n", perms);
}""",
            output="3 1 0\n1",
            point="| sets, & tests, & ~ clears a bit flag.",
        ),
        Slide(
            title="Shifts",
            text="<< shifts bits left, multiplying by powers of two; >> shifts right. x & 1 tests the lowest bit, which is 1 for odd numbers.",
            code=r"""#include <stdio.h>

int main(void) {
    printf("%d %d %d %d\n", 1 << 4, 256 >> 2, 7 & 1, 8 & 1);
}""",
            output="16 64 1 0",
            point="1 << n is 2 to the power n.",
        ),
        Slide(
            title="A linked list",
            text="A struct can point to another of its own kind. Chaining nodes this way builds a list that can grow one node at a time.",
            code=r"""#include <stdio.h>
struct Node { int value; struct Node *next; };
int main(void) {
    struct Node c = {3, NULL}, b = {2, &c}, a = {1, &b};
    int sum = 0;
    for (struct Node *n = &a; n != NULL; n = n->next) sum += n->value;
    printf("%d\n", sum);
}""",
            output="6",
            point="Follow next pointers until NULL.",
        ),
        Slide(
            title="Padding",
            text="The compiler may add unused bytes between fields so each one is aligned in memory. A char then an int usually takes 8 bytes, not 5.",
            code=r"""#include <stdio.h>
struct Mixed { char c; int i; };
struct Packed2 { char a; char b; };
int main(void) {
    printf("%zu %zu\n", sizeof(struct Mixed), sizeof(struct Packed2));
}""",
            output="8 2",
            point="A struct can be bigger than its fields add up to.",
        ),
        Slide(
            title="Check before overflowing",
            text="Signed overflow is undefined behaviour, so you cannot check for it after the fact. Test whether the addition would overflow before you do it.",
            code=r"""#include <stdio.h>
#include <limits.h>
int safe_add(int a, int b, int *out) {
    if ((b > 0 && a > INT_MAX - b) || (b < 0 && a < INT_MIN - b)) return 0;
    *out = a + b; return 1;
}
int main(void) {
    int r;
    printf("%d %d\n", safe_add(INT_MAX, 1, &r), safe_add(2, 3, &r) ? r : -1);
}""",
            output="0 5",
            point="Prevent overflow; never try to detect it afterwards.",
        ),
        Slide(
            title="A small stack type",
            text="A struct plus functions that take a pointer to it is C's version of a class. Keep all access in those functions and the rules stay in one place.",
            code=r"""#include <stdio.h>
typedef struct { int items[8]; int top; } Stack;
int push(Stack *s, int v) { if (s->top == 8) return 0; s->items[s->top++] = v; return 1; }
int pop(Stack *s) { return s->items[--s->top]; }
int main(void) {
    Stack s = {.top = 0};
    push(&s, 1); push(&s, 2); push(&s, 3);
    printf("%d ", pop(&s));
    printf("%d\n", pop(&s));
}""",
            output="3 2",
            point="Struct + functions taking a pointer = a type with rules.",
        ),
        Slide(
            title="Tools that catch C bugs",
            text="C will not protect you, so let tools do it: compile with -Wall -Wextra, and run tests under -fsanitize=address,undefined to catch bad memory use the moment it happens.",
            code=r"""#include <stdio.h>
// cc -std=c17 -Wall -Wextra -fsanitize=address,undefined main.c
int main(void) {
    int a[3] = {1, 2, 3};
    int sum = 0;
    for (int i = 0; i < 3; i++) sum += a[i];
    printf("%d\n", sum);
}""",
            output="6",
            point="Warnings and sanitizers find C's silent bugs for you.",
        ),
    ),
)
