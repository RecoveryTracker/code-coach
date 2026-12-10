"""Modern C++: a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles each `code`
as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="cpp-modern",
    title="Modern C++",
    language="cpp",
    blurb="Structured bindings, optional, variant, ranges and views, if constexpr, string_view, span, fixed-width "
    "integers, format alignment, brace pitfalls and named algorithms.",
    slides=(
        Slide(
            title="Structured bindings",
            text="auto [a, b] unpacks a pair, a struct or a map entry into named variables in one step.",
            code=r"""#include <iostream>
#include <map>
#include <string>
int main() {
    std::map<std::string, int> m = {{"a", 1}, {"b", 2}};
    for (const auto& [key, value] : m) std::cout << key << value << '\n';
}""",
            output="a1\nb2",
            point="auto [k, v] names the parts of a pair or struct.",
        ),
        Slide(
            title="std::optional",
            text="optional<T> holds a value or nothing, which makes 'might fail' part of the type. value_or supplies a fallback. from_chars parses numbers without exceptions.",
            code=r"""#include <charconv>
#include <iostream>
#include <optional>
#include <string_view>
std::optional<int> parse(std::string_view s) {
    int v; auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
    if (ec != std::errc{} || end != s.data() + s.size()) return std::nullopt;
    return v;
}
int main() { std::cout << parse("42").value_or(-1) << ' ' << parse("4x").value_or(-1) << '\n'; }""",
            output="42 -1",
            point="Return optional<T> instead of a magic 'not found' value.",
        ),
        Slide(
            title="std::variant",
            text="A variant holds exactly one of several types. std::visit calls your function with whichever value it currently holds.",
            code=r"""#include <iostream>
#include <string>
#include <variant>
int main() {
    std::variant<int, std::string> v = 5;
    auto show = [](const auto& x) { std::cout << x << '\n'; };
    std::visit(show, v);
    v = std::string("hi");
    std::visit(show, v);
}""",
            output="5\nhi",
            point="variant: a type-safe 'one of these'.",
        ),
        Slide(
            title="Ranges and views",
            text="Views compose lazily with |, like a pipeline. Nothing is computed or copied until you loop over the result.",
            code=r"""#include <iostream>
#include <ranges>
#include <vector>
int main() {
    std::vector<int> v = {1, 2, 3, 4, 5, 6};
    auto evens_squared = v | std::views::filter([](int n) { return n % 2 == 0; })
                           | std::views::transform([](int n) { return n * n; });
    for (int x : evens_squared) std::cout << x << ' ';
    std::cout << "end\n";
}""",
            output="4 16 36 end",
            point="Views are lazy pipelines over existing data.",
        ),
        Slide(
            title="if constexpr",
            text="if constexpr chooses a branch at compile time, so a template can do different things for different types. The branch not taken is never compiled.",
            code=r"""#include <iostream>
#include <string>
#include <type_traits>
template <typename T>
std::string describe(T x) {
    if constexpr (std::is_integral_v<T>) return "int " + std::to_string(x);
    else return "other";
}
int main() { std::cout << describe(5) << ", " << describe(2.5) << '\n'; }""",
            output="int 5, other",
            point="if constexpr: compile-time branching inside templates.",
        ),
        Slide(
            title="string_view is cheap",
            text="Trimming a string_view just moves its edges; no characters are copied. That makes it ideal for parsing.",
            code=r"""#include <iostream>
#include <string_view>
int main() {
    std::string_view sv = "hello world";
    sv.remove_prefix(6);
    std::cout << sv << ' ' << sv.size() << '\n';
}""",
            output="world 5",
            point="Take read-only text as std::string_view.",
        ),
        Slide(
            title="std::span",
            text="span<const int> is a view over any run of ints: a C array, a std::array or a vector. One function then serves them all, with no copies.",
            code=r"""#include <array>
#include <iostream>
#include <span>
#include <vector>
int sum(std::span<const int> xs) { int s = 0; for (int x : xs) s += x; return s; }
int main() {
    std::array<int, 3> a = {1, 2, 3};
    std::vector<int> v = {4, 5, 6};
    std::cout << sum(a) << ' ' << sum(v) << '\n';
}""",
            output="6 15",
            point="Take contiguous data as std::span.",
        ),
        Slide(
            title="Exact-size integers",
            text="int's size can vary between systems. <cstdint> gives exact sizes such as int64_t, and numeric_limits tells you each type's range.",
            code=r"""#include <cstdint>
#include <iostream>
#include <limits>
int main() {
    std::int64_t big = 9'000'000'000;
    std::cout << big << ' ' << std::numeric_limits<std::int32_t>::max() << '\n';
}""",
            output="9000000000 2147483647",
            point="Use int64_t and friends when the size matters.",
        ),
        Slide(
            title="format alignment",
            text="In std::format, < aligns left, > right and ^ centres, within the width that follows. Handy for tables.",
            code=r"""#include <format>
#include <iostream>
int main() {
    std::cout << std::format("[{:<6}|{:>6}|{:^6}]\n", "ab", "cd", "ef");
}""",
            output="[ab    |    cd|  ef  ]",
            point="{:<n} left, {:>n} right, {:^n} centre.",
        ),
        Slide(
            title="Braces versus brackets",
            text="vector<int> a(3, 1) means three ones. vector<int> b{3, 1} means the list 3, 1. Braces prefer the list constructor whenever one exists.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> a(3, 1);
    std::vector<int> b{3, 1};
    std::cout << a.size() << ' ' << b.size() << '\n';
}""",
            output="3 2",
            point="(n, value) sizes a vector; {a, b} lists its items.",
        ),
        Slide(
            title="Named algorithms",
            text="Senior C++ code favours named algorithms over raw loops. count_if and all_of say what they do, and they are hard to get wrong.",
            code=r"""#include <algorithm>
#include <iostream>
#include <vector>
int main() {
    std::vector<int> scores = {70, 85, 92, 40};
    auto passed = std::ranges::count_if(scores, [](int s) { return s >= 50; });
    bool all_sat = std::ranges::all_of(scores, [](int s) { return s >= 40; });
    std::cout << passed << ' ' << all_sat << ' ' << std::ranges::max(scores) << '\n';
}""",
            output="3 1 92",
            point="A named algorithm beats a raw loop.",
        ),
        Slide(
            title="Catching bugs with tools",
            text="Compile with -Wall -Wextra, and test under -fsanitize=address,undefined. They catch out-of-range access, use-after-free and overflow the moment it happens.",
            code=r"""#include <iostream>
#include <vector>
// c++ -std=c++20 -Wall -Wextra -fsanitize=address,undefined main.cpp
int main() {
    std::vector<int> v = {1, 2, 3};
    long total = 0;
    for (int x : v) total += x;
    std::cout << total << '\n';
}""",
            output="6",
            point="Warnings + sanitizers on every debug build.",
        ),
    ),
)
