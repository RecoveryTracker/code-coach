"""Functions, Lambdas and Templates (C++): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py compiles each `code` as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="cpp-functions",
    title="Functions, Lambdas and Templates",
    language="cpp",
    blurb="Value versus reference parameters, const&, defaults, lambdas and captures, algorithms with lambdas, "
    "templates, concepts, std::function, pairs and returning by value.",
    slides=(
        Slide(
            title="Value or reference",
            text="A plain parameter is a copy. A reference parameter, int&, is the caller's own variable, so the function can change it.",
            code=r"""#include <iostream>
void bump(int n) { n++; }
void bump_ref(int& n) { n++; }
int main() {
    int a = 1, b = 1;
    bump(a);
    bump_ref(b);
    std::cout << a << ' ' << b << '\n';
}""",
            output="1 2",
            point="T& lets a function change the caller's variable.",
        ),
        Slide(
            title="const& for big inputs",
            text="Passing a vector by value copies all of it. const& passes it without a copy and promises not to change it: the default for anything bigger than a number.",
            code=r"""#include <iostream>
#include <string>
#include <vector>
int count_long(const std::vector<std::string>& words) {
    int n = 0;
    for (const auto& w : words) if (w.size() > 3) ++n;
    return n;
}
int main() { std::cout << count_long({"a", "longer", "word"}) << '\n'; }""",
            output="2",
            point="Take big read-only arguments as const&.",
        ),
        Slide(
            title="Default arguments",
            text="A parameter can have a default value, used when the caller leaves it out. Defaults must come at the end of the list.",
            code=r"""#include <iostream>
#include <string>
std::string greet(const std::string& name, const std::string& hi = "Hello") {
    return hi + ", " + name;
}
int main() {
    std::cout << greet("Ada") << " | " << greet("Ada", "Hi") << '\n';
}""",
            output="Hello, Ada | Hi, Ada",
            point="Defaulted parameters go last.",
        ),
        Slide(
            title="Lambdas",
            text="A lambda is a function written inline, as a value. [] starts it, then parameters, then the body. auto holds it.",
            code=r"""#include <iostream>
int main() {
    auto add = [](int a, int b) { return a + b; };
    auto twice = [](auto f, int x) { return f(f(x, x), x); };
    std::cout << add(2, 3) << ' ' << twice(add, 4) << '\n';
}""",
            output="5 12",
            point="[](params) { body } is a function value.",
        ),
        Slide(
            title="Captures",
            text="The [] lists outside variables the lambda may use. [base] copies the value when the lambda is made; [&base] refers to the live variable.",
            code=r"""#include <iostream>
int main() {
    int base = 10;
    auto by_value = [base](int x) { return x + base; };
    auto by_ref = [&base](int x) { return x + base; };
    base = 100;
    std::cout << by_value(1) << ' ' << by_ref(1) << '\n';
}""",
            output="11 101",
            point="[x] copies now; [&x] reads x later.",
        ),
        Slide(
            title="Lambdas with algorithms",
            text="Algorithms take lambdas to customise them. Here stable_sort orders by length and keeps ties in their original order.",
            code=r"""#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
int main() {
    std::vector<std::string> w = {"pear", "fig", "apple", "kiwi"};
    std::ranges::stable_sort(w, [](const auto& a, const auto& b) { return a.size() < b.size(); });
    for (size_t i = 0; i < w.size(); ++i) std::cout << (i ? " " : "") << w[i];
    std::cout << '\n';
}""",
            output="fig pear kiwi apple",
            point="Pass a lambda to customise an algorithm.",
        ),
        Slide(
            title="Function templates",
            text="A template writes one function for many types. The compiler makes a separate version for each type you use it with.",
            code=r"""#include <iostream>
#include <string>
template <typename T>
T biggest(T a, T b) { return a > b ? a : b; }
int main() {
    std::cout << biggest(3, 9) << ' '
              << biggest(std::string("pear"), std::string("apple")) << '\n';
}""",
            output="9 pear",
            point="template <typename T>: one definition, many types.",
        ),
        Slide(
            title="Concepts constrain templates",
            text="A concept states what a template needs, such as std::integral. Calling it with the wrong type gives a short, clear error instead of pages of template noise.",
            code=r"""#include <concepts>
#include <iostream>
template <std::integral T>
T half(T n) { return n / 2; }
int main() {
    std::cout << half(9) << ' ' << half(100L) << '\n';
    // half(2.5) would not compile: double is not integral
}""",
            output="4 50",
            point="Constrain templates with concepts.",
        ),
        Slide(
            title="std::function",
            text="std::function<int(int)> can hold any callable with that shape: a lambda, a function, a captured closure. A list of them is a pipeline.",
            code=r"""#include <functional>
#include <iostream>
#include <vector>
int main() {
    std::vector<std::function<int(int)>> steps = {
        [](int x) { return x + 1; }, [](int x) { return x * 2; }};
    int x = 3;
    for (const auto& step : steps) x = step(x);
    std::cout << x << '\n';
}""",
            output="8",
            point="std::function stores any callable of the right shape.",
        ),
        Slide(
            title="Returning two values",
            text="Return a std::pair (or a small struct), and unpack it at the call with a structured binding.",
            code=r"""#include <iostream>
#include <utility>
std::pair<int, int> divmod(int a, int b) { return {a / b, a % b}; }
int main() {
    auto [q, r] = divmod(17, 5);
    std::cout << q << ' ' << r << '\n';
}""",
            output="3 2",
            point="Return a pair or struct; unpack with auto [a, b].",
        ),
        Slide(
            title="Compile-time recursion",
            text="A constexpr function can recurse, and when its result is needed as a constant it is worked out by the compiler. The program just prints a number.",
            code=r"""#include <iostream>
constexpr long long fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }
int main() {
    constexpr long long f20 = fact(20);
    static_assert(f20 > 0);
    std::cout << f20 << '\n';
}""",
            output="2432902008176640000",
            point="constexpr recursion runs inside the compiler.",
        ),
        Slide(
            title="Return by value",
            text="Returning a whole vector is cheap: it is moved or built in place, never copied. Do not return a reference to a local variable; it dies when the function ends.",
            code=r"""#include <iostream>
#include <vector>
std::vector<int> squares(int n) {
    std::vector<int> v;
    for (int i = 0; i < n; ++i) v.push_back(i * i);
    return v;
}
int main() {
    auto s = squares(1000); std::cout << s.size() << ' ' << s.back() << '\n';
}""",
            output="1000 998001",
            point="Return containers by value; never a reference to a local.",
        ),
    ),
)
