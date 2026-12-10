"""Containers and Algorithms (C++): a passive deck. Every `output` was worked out by hand and tests/test_slides.py
compiles each `code` as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="cpp-containers",
    title="Containers and Algorithms",
    language="cpp",
    blurb="vector, const auto&, at versus [], sort, accumulate and count, map and the [] trap, counting words, "
    "unordered_map, set, erase_if and std::array.",
    slides=(
        Slide(
            title="std::vector",
            text="A vector is a growable array, and the default container to reach for. push_back adds to the end, and size, front and back answer the obvious questions.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> v = {3, 1, 2};
    v.push_back(5);
    std::cout << v.size() << ' ' << v.front() << ' ' << v.back() << '\n';
}""",
            output="4 3 5",
            point="When in doubt, use std::vector.",
        ),
        Slide(
            title="Loop with const auto&",
            text="for (auto n : names) copies each string. for (const auto& n : names) reads them in place with no copies, and promises not to change them.",
            code=r"""#include <iostream>
#include <string>
#include <vector>
int main() {
    std::vector<std::string> names = {"Ada", "Linus"};
    for (const auto& n : names) std::cout << n << " has " << n.size() << '\n';
}""",
            output="Ada has 3\nLinus has 5",
            point="Read containers with const auto& to avoid copies.",
        ),
        Slide(
            title="at() checks, [] does not",
            text="v[10] on a short vector is undefined behaviour: no error, just bad memory. v.at(10) checks and throws std::out_of_range.",
            code=r"""#include <iostream>
#include <stdexcept>
#include <vector>
int main() {
    std::vector<int> v = {1, 2, 3};
    try { std::cout << v.at(10) << '\n'; }
    catch (const std::out_of_range&) { std::cout << "out of range\n"; }
}""",
            output="out of range",
            point="Use .at() when an index might be bad.",
        ),
        Slide(
            title="Sorting",
            text="std::sort takes the begin and end of a range. C++20's std::ranges::sort takes the container itself, and both can be given a comparison.",
            code=r"""#include <algorithm>
#include <iostream>
#include <vector>
int main() {
    std::vector<int> v = {5, 2, 9, 1};
    std::ranges::sort(v);
    for (size_t i = 0; i < v.size(); ++i) std::cout << (i ? " " : "") << v[i];
    std::cout << '\n';
}""",
            output="1 2 5 9",
            point="std::ranges::sort(v) sorts the whole container.",
        ),
        Slide(
            title="accumulate and count",
            text="The standard algorithms replace hand-written loops with names that say what they do. accumulate adds up a range; count counts matches.",
            code=r"""#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
int main() {
    std::vector<int> v = {2, 4, 2, 7};
    std::cout << std::accumulate(v.begin(), v.end(), 0) << ' '
              << std::ranges::count(v, 2) << '\n';
}""",
            output="15 2",
            point="Name the loop: accumulate, count, find, all_of...",
        ),
        Slide(
            title="std::map",
            text="A map stores key and value pairs, kept sorted by key. Structured bindings, [name, age], unpack each pair in a loop.",
            code=r"""#include <iostream>
#include <map>
#include <string>
int main() {
    std::map<std::string, int> ages = {{"Ada", 36}, {"Linus", 28}};
    ages["Grace"] = 45;
    for (const auto& [name, age] : ages) std::cout << name << '=' << age << '\n';
}""",
            output="Ada=36\nGrace=45\nLinus=28",
            point="std::map keeps keys sorted.",
        ),
        Slide(
            title="map[] inserts",
            text="Reading m[key] for a missing key quietly inserts it with a default value. Use contains or find when you only want to look.",
            code=r"""#include <iostream>
#include <map>
#include <string>
int main() {
    std::map<std::string, int> m;
    int x = m["missing"];
    std::cout << x << ' ' << m.size() << ' ' << m.contains("other") << '\n';
}""",
            output="0 1 0",
            point="m[key] can insert; m.contains(key) only looks.",
        ),
        Slide(
            title="Counting words",
            text="An istringstream reads words one by one with >>. ++counts[w] uses the insert-on-read behaviour on purpose: a new word starts at 0.",
            code=r"""#include <iostream>
#include <map>
#include <sstream>
int main() {
    std::istringstream in("the cat the hat");
    std::map<std::string, int> counts;
    for (std::string w; in >> w;) ++counts[w];
    for (const auto& [w, n] : counts) std::cout << w << '=' << n << '\n';
}""",
            output="cat=1\nhat=1\nthe=2",
            point="++counts[word] is the classic word counter.",
        ),
        Slide(
            title="unordered_map",
            text="unordered_map uses hashing: lookups are faster on average, but it keeps no order. Pick map when you need sorted keys.",
            code=r"""#include <iostream>
#include <string>
#include <unordered_map>
int main() {
    std::unordered_map<std::string, int> stock = {{"pen", 3}};
    stock["ink"] += 2;
    std::cout << stock.size() << ' ' << stock["pen"] << ' ' << stock.contains("cap") << '\n';
}""",
            output="2 3 0",
            point="unordered_map: fast lookups, no order.",
        ),
        Slide(
            title="std::set",
            text="A set keeps each value once, in sorted order. insert reports whether the value was new.",
            code=r"""#include <iostream>
#include <set>
int main() {
    std::set<int> s = {3, 1, 3, 2};
    bool added = s.insert(1).second;
    for (int x : s) std::cout << x << ' ';
    std::cout << "| size " << s.size() << " | added " << added << '\n';
}""",
            output="1 2 3 | size 3 | added 0",
            point="std::set: unique values, sorted.",
        ),
        Slide(
            title="Removing with erase_if",
            text="C++20's std::erase_if removes every element that matches a test, in one safe call. Erasing inside a hand-written loop is easy to get wrong.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> v = {1, 2, 3, 4, 5, 6};
    std::erase_if(v, [](int x) { return x % 2 == 0; });
    for (int x : v) std::cout << x << ' ';
    std::cout << "(size " << v.size() << ")\n";
}""",
            output="1 3 5 (size 3)",
            point="std::erase_if(container, test) removes matches safely.",
        ),
        Slide(
            title="std::array: fixed size",
            text="std::array is a fixed-size array that knows its size and works with the algorithms, without C arrays' habit of turning into pointers.",
            code=r"""#include <array>
#include <iostream>
int main() {
    std::array<int, 3> a = {10, 20, 30};
    int sum = 0;
    for (int x : a) sum += x;
    std::cout << a.size() << ' ' << sum << '\n';
}""",
            output="3 60",
            point="Prefer std::array to a C array when the size is fixed.",
        ),
    ),
)
