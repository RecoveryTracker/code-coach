"""C++ Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles each `code`
as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="cpp-basics",
    title="C++ Basics",
    language="cpp",
    blurb="A first program, std::cout, types and auto, std::string, integer maths, narrowing, constexpr, references, "
    "range-for, std::format, conversions and enum class.",
    slides=(
        Slide(
            title="Your first program",
            text="std::cout is the standard output stream, and << sends values into it. std:: means the name comes from the standard library.",
            code=r"""#include <iostream>

int main() {
    std::cout << "Hello, C++!\n";
}""",
            output="Hello, C++!",
            point="std::cout << value prints; '\\n' ends the line.",
        ),
        Slide(
            title="Types and auto",
            text="Every variable has a type, fixed when it is declared. auto lets the compiler work the type out from the value. A bool prints as 1 or 0.",
            code=r"""#include <iostream>
#include <string>
int main() {
    int age = 36;
    double price = 9.5;
    auto name = std::string("Ada");
    bool ready = true;
    std::cout << name << ' ' << age << ' ' << price << ' ' << ready << '\n';
}""",
            output="Ada 36 9.5 1",
            point="auto infers the type; it is still fixed from then on.",
        ),
        Slide(
            title="std::string",
            text="std::string is a real string type: it grows as needed, += appends, and it knows its own size. find returns the position of a match.",
            code=r"""#include <iostream>
#include <string>
int main() {
    std::string s = "Hello";
    s += ", world";
    std::cout << s.size() << ' ' << s.substr(0, 5) << ' ' << s.find("world") << '\n';
}""",
            output="12 Hello 7",
            point="Use std::string, not C's char arrays.",
        ),
        Slide(
            title="== works on strings",
            text="Unlike C, comparing two std::strings with == compares their text. < compares them alphabetically.",
            code=r"""#include <iostream>
#include <string>
int main() {
    std::string a = "cat", b = "cat", c = "dog";
    std::cout << (a == b) << ' ' << (a < c) << '\n';
}""",
            output="1 1",
            point="std::string compares by content.",
        ),
        Slide(
            title="Integer division",
            text="int divided by int is an int; the fraction is thrown away. Make one side a double to keep it. cout shows up to six significant digits by default.",
            code=r"""#include <iostream>

int main() {
    std::cout << 7 / 2 << ' ' << 7 / 2.0 << ' ' << 1.0 / 3 << '\n';
}""",
            output="3 3.5 0.333333",
            point="int / int drops the fraction.",
        ),
        Slide(
            title="Brace initialisation",
            text="int a = 3.9 silently drops the fraction. Writing int b{3.9} instead is a compile error, so braces catch accidental narrowing.",
            code=r"""#include <iostream>

int main() {
    int a = 3.9;      // quietly becomes 3
    // int b{3.9};    would not compile: narrowing
    int c{3};
    std::cout << a << ' ' << c << '\n';
}""",
            output="3 3",
            point="Prefer {} initialisation: it refuses to lose data.",
        ),
        Slide(
            title="constexpr: work at compile time",
            text="A constexpr function can run while compiling. static_assert checks a condition at compile time, so a wrong result stops the build.",
            code=r"""#include <iostream>

constexpr int square(int n) { return n * n; }

int main() {
    constexpr int area = square(4);
    static_assert(area == 16);
    std::cout << area << '\n';
}""",
            output="16",
            point="constexpr moves work, and checks, to compile time.",
        ),
        Slide(
            title="References",
            text="A reference is another name for an existing variable. Writing through the reference changes the original.",
            code=r"""#include <iostream>

int main() {
    int x = 1;
    int& r = x;
    r = 5;
    std::cout << x << '\n';
}""",
            output="5",
            point="int& r = x makes r another name for x.",
        ),
        Slide(
            title="Range-for",
            text="for (item : container) visits each element without an index. It works on arrays, vectors, strings and every standard container.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> scores = {70, 85, 92};
    int total = 0;
    for (int s : scores) total += s;
    std::cout << total << '\n';
}""",
            output="247",
            point="for (auto x : container) for every element.",
        ),
        Slide(
            title="std::format",
            text="std::format fills {} placeholders, much like Python's format. {:.2f} gives two decimal places and {:>5} right-aligns in a width of 5.",
            code=r"""#include <format>
#include <iostream>
int main() {
    std::cout << std::format("{} is {}\n", "Ada", 36);
    std::cout << std::format("{:.2f} [{:>5}]\n", 3.14159, "hi");
}""",
            output="Ada is 36\n3.14 [   hi]",
            point="std::format(\"{}\", x) for readable, type-safe formatting.",
        ),
        Slide(
            title="Text to numbers and back",
            text="std::stoi reads an int from a string, and std::to_string turns a number into one. stoi throws if the text does not start with a number.",
            code=r"""#include <iostream>
#include <string>
int main() {
    int n = std::stoi("42");
    std::string s = std::to_string(7) + "!";
    std::cout << n + 1 << ' ' << s << '\n';
}""",
            output="43 7!",
            point="stoi reads numbers; to_string writes them.",
        ),
        Slide(
            title="enum class",
            text="enum class names a set of values that do not leak into the surrounding code or quietly turn into ints. You write Color::Green and convert explicitly when you need the number.",
            code=r"""#include <iostream>

enum class Color { Red, Green, Blue };

int main() {
    Color c = Color::Green;
    std::cout << (c == Color::Green) << ' ' << static_cast<int>(c) << '\n';
}""",
            output="1 1",
            point="Prefer enum class to plain enum.",
        ),
    ),
)
