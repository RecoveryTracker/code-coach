"""Ownership and Memory (C++): a passive deck. Every `output` was worked out by hand and tests/test_slides.py
compiles each `code` as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="cpp-memory",
    title="Ownership and Memory",
    language="cpp",
    blurb="unique_ptr, shared_ptr and weak_ptr, automatic clean-up, move semantics, copy versus move, string_view "
    "lifetimes, raw new/delete, and ownership in function signatures.",
    slides=(
        Slide(
            title="Smart pointers own memory",
            text="Modern C++ rarely writes new and delete. std::make_unique allocates an object, and the unique_ptr frees it automatically when it goes out of scope.",
            code=r"""#include <iostream>
#include <memory>
int main() {
    auto p = std::make_unique<int>(42);
    *p += 1;
    std::cout << *p << '\n';
}""",
            output="43",
            point="Use make_unique instead of new.",
        ),
        Slide(
            title="unique_ptr has one owner",
            text="A unique_ptr cannot be copied, only moved. After std::move the old pointer is empty and the new one owns the object.",
            code=r"""#include <iostream>
#include <memory>
#include <string>
int main() {
    auto a = std::make_unique<std::string>("hi");
    auto b = std::move(a);
    std::cout << (a == nullptr) << ' ' << *b << '\n';
}""",
            output="1 hi",
            point="unique_ptr: exactly one owner; hand it over with std::move.",
        ),
        Slide(
            title="Freed at end of scope",
            text="When the owning unique_ptr's scope ends, the object is destroyed right then, every time, even if an exception was thrown.",
            code=r"""#include <iostream>
#include <memory>
struct Res { Res() { std::cout << "made\n"; } ~Res() { std::cout << "freed\n"; } };
int main() {
    {
        auto p = std::make_unique<Res>();
        std::cout << "using\n";
    }
    std::cout << "after\n";
}""",
            output="made\nusing\nfreed\nafter",
            point="No delete to forget: scope end frees it.",
        ),
        Slide(
            title="shared_ptr counts owners",
            text="shared_ptr allows several owners and counts them. The object is freed when the last owner goes away. Reach for it only when ownership truly is shared.",
            code=r"""#include <iostream>
#include <memory>
int main() {
    auto a = std::make_shared<int>(5);
    {
        auto b = a;
        std::cout << a.use_count() << '\n';
    }
    std::cout << a.use_count() << '\n';
}""",
            output="2\n1",
            point="shared_ptr frees when the last owner is gone.",
        ),
        Slide(
            title="weak_ptr watches without owning",
            text="A weak_ptr observes a shared object without keeping it alive. lock gives a shared_ptr if it still exists. This is how ownership cycles are broken.",
            code=r"""#include <iostream>
#include <memory>
int main() {
    std::weak_ptr<int> w;
    {
        auto s = std::make_shared<int>(7); w = s;
        std::cout << w.expired() << ' ' << *w.lock() << '\n';
    }
    std::cout << w.expired() << '\n';
}""",
            output="0 7\n1",
            point="weak_ptr: a non-owning link that knows when the target died.",
        ),
        Slide(
            title="Move instead of copy",
            text="Moving steals the insides of an object instead of copying them, which is cheap even for a huge vector. A vector you have moved from is left empty.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> v(1000000, 7);
    auto w = std::move(v);
    std::cout << w.size() << ' ' << v.size() << '\n';
}""",
            output="1000000 0",
            point="std::move hands over contents; don't use the old object after.",
        ),
        Slide(
            title="Copy or move?",
            text="A copy constructor runs for named values; a move constructor for temporaries and std::move. Mark moves noexcept so containers can use them.",
            code=r"""#include <iostream>
struct T {
    T() = default;
    T(const T&) { std::cout << "copy\n"; }
    T(T&&) noexcept { std::cout << "move\n"; }
};
int main() {
    T a;
    T b = a; T c = std::move(a);
}""",
            output="copy\nmove",
            point="Named values copy; std::move and temporaries move.",
        ),
        Slide(
            title="Moving into containers",
            text="push_back(std::move(s)) moves a string into a vector instead of copying it. emplace_back builds the element directly in place from constructor arguments.",
            code=r"""#include <iostream>
#include <string>
#include <vector>
int main() {
    std::vector<std::string> names;
    std::string s = "Ada";
    names.push_back(std::move(s));
    names.emplace_back(3, 'z');
    std::cout << names[0] << ' ' << names[1] << ' ' << names.size() << '\n';
}""",
            output="Ada zzz 2",
            point="emplace_back(args...) constructs in place.",
        ),
        Slide(
            title="string_view borrows",
            text="std::string_view is a cheap, read-only window onto text someone else owns. It must never outlive that text, so return it only when it points into the caller's data.",
            code=r"""#include <iostream>
#include <string_view>
std::string_view first_word(std::string_view s) {
    return s.substr(0, s.find(' '));
}
int main() {
    std::cout << first_word("hello world") << '\n';
}""",
            output="hello",
            point="A view never owns: keep the original alive.",
        ),
        Slide(
            title="Raw new and delete",
            text="You can still manage memory by hand, but every new needs exactly one matching delete (delete[] for arrays). One early return or exception leaks it. Prefer containers.",
            code=r"""#include <iostream>
int main() {
    int* p = new int[3]{1, 2, 3};
    int sum = p[0] + p[1] + p[2];
    delete[] p;
    std::cout << sum << '\n';
}""",
            output="6",
            point="new[] needs delete[]; a vector needs nothing.",
        ),
        Slide(
            title="Ownership in signatures",
            text="Parameter types document ownership. const T& borrows for the call; a unique_ptr by value takes ownership for good, and the caller must std::move it in.",
            code=r"""#include <iostream>
#include <memory>
#include <string>
void use(const std::string& s) { std::cout << "using " << s << '\n'; }
void take(std::unique_ptr<std::string> s) { std::cout << "took " << *s << '\n'; }
int main() {
    auto w = std::make_unique<std::string>("w");
    use(*w); take(std::move(w));
    std::cout << (w ? "still own" : "gave away") << '\n';
}""",
            output="using w\ntook w\ngave away",
            point="Borrow with const&; transfer with unique_ptr by value.",
        ),
        Slide(
            title="Dangling references",
            text="A reference into a vector is invalidated when the vector reallocates. Hold an index instead, or re-fetch after adding.",
            code=r"""#include <iostream>
#include <vector>
int main() {
    std::vector<int> v = {1, 2, 3};
    size_t first = 0;               // an index survives growth
    for (int i = 0; i < 100; ++i) v.push_back(i);
    v[first] = 42;
    std::cout << v[0] << ' ' << v.size() << '\n';
}""",
            output="42 103",
            point="push_back can move elements; old references then dangle.",
        ),
    ),
)
