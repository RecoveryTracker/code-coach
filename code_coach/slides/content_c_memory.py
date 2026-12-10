"""Strings and Memory (C): a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles
each `code` as C17 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="c-memory",
    title="Strings and Memory",
    language="c",
    blurb="C strings and the zero byte, snprintf, strcmp, changing characters, malloc and free, calloc, realloc, "
    "copying strings, memset and memcpy, strtol.",
    slides=(
        Slide(
            title="A string is a char array",
            text="\"hi\" takes three bytes: 'h', 'i' and the terminating '\\0'. strlen counts up to the zero byte; sizeof counts the whole array.",
            code=r"""#include <stdio.h>
#include <string.h>

int main(void) {
    char s[] = "hi";
    printf("%zu %zu\n", sizeof s, strlen(s));
}""",
            output="3 2",
            point="A C string needs one extra byte for its '\\0'.",
        ),
        Slide(
            title="Building strings with snprintf",
            text="snprintf formats like printf but writes into a buffer, never past the size you give it. It is the safe way to build text in C.",
            code=r"""#include <stdio.h>

int main(void) {
    char buf[32];
    snprintf(buf, sizeof buf, "%s is %d", "Ada", 36);
    puts(buf);
}""",
            output="Ada is 36",
            point="snprintf(buf, sizeof buf, ...) cannot overflow buf.",
        ),
        Slide(
            title="snprintf truncates safely",
            text="When the text does not fit, snprintf cuts it short and still ends it with '\\0'. Its return value is the length it wanted, so you can detect the cut.",
            code=r"""#include <stdio.h>

int main(void) {
    char small[6];
    int wanted = snprintf(small, sizeof small, "%s", "abcdefgh");
    printf("%s %d\n", small, wanted);
}""",
            output="abcde 8",
            point="If snprintf returns >= the size, the text was cut.",
        ),
        Slide(
            title="Comparing strings",
            text="== on two strings compares their addresses, not their letters. strcmp compares the text and returns 0 when they match.",
            code=r"""#include <stdio.h>
#include <string.h>

int main(void) {
    char a[] = "cat", b[] = "cat";
    printf("%d %d\n", a == b, strcmp(a, b) == 0);
}""",
            output="0 1",
            point="Compare strings with strcmp(a, b) == 0.",
        ),
        Slide(
            title="Changing characters",
            text="A char array can be changed in place. Loop until the zero byte; toupper wants an unsigned char, so cast first.",
            code=r"""#include <stdio.h>
#include <ctype.h>

int main(void) {
    char s[] = "hello";
    for (char *p = s; *p; p++) *p = (char)toupper((unsigned char)*p);
    puts(s);
}""",
            output="HELLO",
            point="Loop over a C string until *p is '\\0'.",
        ),
        Slide(
            title="malloc and free",
            text="malloc asks for memory at run time and returns NULL if there is none. Every malloc needs exactly one free when you are done.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int *a = malloc(3 * sizeof *a);
    if (a == NULL) return 1;
    for (int i = 0; i < 3; i++) a[i] = i * 10;
    printf("%d %d %d\n", a[0], a[1], a[2]);
    free(a);
}""",
            output="0 10 20",
            point="Check malloc for NULL; free what you malloc, once.",
        ),
        Slide(
            title="calloc starts at zero",
            text="malloc's memory holds leftover garbage. calloc takes a count and a size and fills the memory with zeros.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int *a = calloc(4, sizeof *a);
    if (a == NULL) return 1;
    printf("%d %d %d %d\n", a[0], a[1], a[2], a[3]);
    free(a);
}""",
            output="0 0 0 0",
            point="Use calloc when you need zeroed memory.",
        ),
        Slide(
            title="Growing with realloc",
            text="A growable array doubles its capacity whenever it fills up. realloc makes the block bigger, copying the contents if it has to move.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int cap = 2, len = 0, *a = malloc(2 * sizeof *a);
    for (int i = 0; i < 5; i++) {
        if (len == cap) { cap *= 2; a = realloc(a, cap * sizeof *a); }
        a[len++] = i;
    }
    printf("%d %d %d\n", len, cap, a[4]); free(a);
}""",
            output="5 8 4",
            point="Double the capacity when full: cheap growth on average.",
        ),
        Slide(
            title="Copying a string",
            text="Assigning a pointer does not copy the text: both point at the same bytes. A real copy needs strlen + 1 bytes and strcpy (or strdup).",
            code=r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    const char *src = "Ada";
    char *copy = malloc(strlen(src) + 1);
    strcpy(copy, src);
    copy[0] = 'J';
    printf("%s %s\n", src, copy); free(copy);
}""",
            output="Ada Jda",
            point="Copy text into new memory: strlen + 1 for the '\\0'.",
        ),
        Slide(
            title="After free",
            text="Using memory after freeing it, or freeing it twice, is undefined behaviour and a classic security hole. Setting the pointer to NULL turns later mistakes into clear checks.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int *p = malloc(sizeof *p);
    free(p);
    p = NULL;
    if (p == NULL) printf("freed and cleared\n");
}""",
            output="freed and cleared",
            point="free(p); p = NULL; is a good habit.",
        ),
        Slide(
            title="memset and memcpy",
            text="memset fills a block of bytes, usually with zero. memcpy copies a number of bytes from one place to another.",
            code=r"""#include <stdio.h>
#include <string.h>
int main(void) {
    int a[4], b[4] = {1, 2, 3, 4};
    memset(a, 0, sizeof a);
    memcpy(a, b, 2 * sizeof b[0]);
    printf("%d %d %d %d\n", a[0], a[1], a[2], a[3]);
}""",
            output="1 2 0 0",
            point="Sizes are in bytes: multiply counts by sizeof.",
        ),
        Slide(
            title="Parsing numbers with strtol",
            text="strtol reads a number from text and reports where it stopped, so you can tell whether all the input was a number. atoi cannot tell you.",
            code=r"""#include <stdio.h>
#include <stdlib.h>
int main(void) {
    const char *s = "42abc";
    char *end;
    long n = strtol(s, &end, 10);
    printf("%ld rest=%s\n", n, end);
}""",
            output="42 rest=abc",
            point="Prefer strtol to atoi: it reports where parsing stopped.",
        ),
    ),
)
