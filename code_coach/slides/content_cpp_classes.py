"""Classes and RAII (C++): a passive deck. Every `output` was worked out by hand and tests/test_slides.py compiles
each `code` as C++20 and runs it, requiring the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="cpp-classes",
    title="Classes and RAII",
    language="cpp",
    blurb="Classes, private data, const methods, constructors and destructors (RAII), operators, defaulted <=>, "
    "virtual functions, slicing, static members, explicit and the rule of zero.",
    slides=(
        Slide(
            title="A class",
            text="A class bundles data with the functions that work on it. The constructor's : list sets fields up, and const after a method promises it changes nothing.",
            code=r"""#include <iostream>
#include <string>
class Dog {
public:
    explicit Dog(std::string name) : name_(std::move(name)) {}
    std::string speak() const { return name_ + " says woof"; }
private:
    std::string name_;
};
int main() { std::cout << Dog("Rex").speak() << '\n'; }""",
            output="Rex says woof",
            point="Fields private, methods public, read-only methods const.",
        ),
        Slide(
            title="Guarding the data",
            text="Private fields can only change through the class's own methods, so each method can enforce the rules. Here a deposit must be positive.",
            code=r"""#include <iostream>
#include <stdexcept>
class Account { int balance_ = 0;
public:
    void deposit(int n) { if (n <= 0) throw std::invalid_argument("positive only"); balance_ += n; }
    int balance() const { return balance_; }
};
int main() { Account a; a.deposit(50);
    try { a.deposit(-5); } catch (const std::invalid_argument& e) { std::cout << e.what() << ' ' << a.balance() << '\n'; }
}""",
            output="positive only 50",
            point="Methods enforce the rules; fields stay private.",
        ),
        Slide(
            title="Destructors and RAII",
            text="A destructor runs automatically when an object goes out of scope. Tying a resource's release to that is RAII, the core C++ idea: clean-up cannot be forgotten.",
            code=r"""#include <iostream>
#include <string>
struct Noisy { std::string n;
    Noisy(std::string n) : n(n) { std::cout << "hello " << n << '\n'; }
    ~Noisy() { std::cout << "bye " << n << '\n'; }
};
int main() {
    Noisy a("a"); { Noisy b("b"); }
    std::cout << "end\n";
}""",
            output="hello a\nhello b\nbye b\nend\nbye a",
            point="Resources released in destructors: RAII.",
        ),
        Slide(
            title="Operator overloading",
            text="You can define what + or << mean for your own types, so they read like built-in ones.",
            code=r"""#include <iostream>
struct Vec { double x, y; };
Vec operator+(Vec a, Vec b) { return {a.x + b.x, a.y + b.y}; }
std::ostream& operator<<(std::ostream& os, Vec v) {
    return os << '(' << v.x << ", " << v.y << ')';
}
int main() {
    std::cout << Vec{1, 2} + Vec{3, 4} << '\n';
}""",
            output="(4, 6)",
            point="Overload operators only where the meaning is obvious.",
        ),
        Slide(
            title="Comparisons for free",
            text="Defaulting the spaceship operator <=> gives a type all six comparisons, comparing fields in order.",
            code=r"""#include <compare>
#include <iostream>
struct Version {
    int major, minor;
    auto operator<=>(const Version&) const = default;
};
int main() {
    std::cout << (Version{1, 2} < Version{1, 10}) << ' ' << (Version{2, 0} == Version{2, 0}) << '\n';
}""",
            output="1 1",
            point="auto operator<=>(...) const = default; gives all comparisons.",
        ),
        Slide(
            title="virtual functions",
            text="A virtual function is chosen by the object's real type, even through a base-class pointer. A base class used this way needs a virtual destructor.",
            code=r"""#include <iostream>
#include <memory>
struct Shape { virtual ~Shape() = default; virtual double area() const = 0; };
struct Square : Shape { double s; Square(double s) : s(s) {} double area() const override { return s * s; } };
struct Circle : Shape { double r; Circle(double r) : r(r) {} double area() const override { return 3.0 * r * r; } };
int main() {
    std::unique_ptr<Shape> shapes[] = {std::make_unique<Square>(2), std::make_unique<Circle>(1)};
    for (const auto& s : shapes) std::cout << s->area() << '\n';
}""",
            output="4\n3",
            point="virtual + override: the real type decides.",
        ),
        Slide(
            title="Forgetting virtual",
            text="A non-virtual method is chosen by the type you call it through, not the real object. Mark overrides with override, and the compiler catches a missing virtual.",
            code=r"""#include <iostream>
struct A {
    const char* name() const { return "A"; }
    virtual const char* vname() const { return "A"; }
};
struct B : A {
    const char* name() const { return "B"; }
    const char* vname() const override { return "B"; }
};
int main() { B b; const A& a = b; std::cout << a.name() << a.vname() << '\n'; }""",
            output="AB",
            point="Always write override; it checks the base is virtual.",
        ),
        Slide(
            title="Slicing",
            text="Copying a derived object into a base-class variable keeps only the base part, and its overrides are lost. Use references or pointers for polymorphism.",
            code=r"""#include <iostream>
struct Base { virtual ~Base() = default; virtual const char* who() const { return "base"; } };
struct Derived : Base { const char* who() const override { return "derived"; } };
int main() {
    Derived d;
    Base copy = d;
    const Base& ref = d;
    std::cout << copy.who() << ' ' << ref.who() << '\n';
}""",
            output="base derived",
            point="Pass polymorphic objects by reference, never by value.",
        ),
        Slide(
            title="static members",
            text="A static member belongs to the class, shared by every object. inline lets you define it right inside the class.",
            code=r"""#include <iostream>
struct Counter {
    static inline int made = 0;
    Counter() { ++made; }
};
int main() {
    Counter a, b;
    std::cout << Counter::made << '\n';
}""",
            output="2",
            point="static: one per class, not one per object.",
        ),
        Slide(
            title="explicit constructors",
            text="A one-argument constructor lets C++ convert silently, so run(5.0) would quietly become run(Meters(5.0)). explicit forbids that and makes callers say what they mean.",
            code=r"""#include <iostream>
struct Meters {
    explicit Meters(double v) : value(v) {}
    double value;
};
void run(Meters m) { std::cout << "ran " << m.value << "m\n"; }
int main() {
    run(Meters{5.0});
    // run(5.0);  would not compile thanks to explicit
}""",
            output="ran 5m",
            point="Mark single-argument constructors explicit.",
        ),
        Slide(
            title="The rule of zero",
            text="Build classes from members that manage themselves, like string and vector. Then you write no destructor or copy code, and copies are correct automatically.",
            code=r"""#include <iostream>
#include <string>
#include <vector>
struct Playlist { std::string name; std::vector<std::string> songs; };
int main() {
    Playlist a{"mix", {"x"}};
    Playlist b = a;
    b.songs.push_back("y");
    std::cout << a.songs.size() << ' ' << b.songs.size() << '\n';
}""",
            output="1 2",
            point="Let members manage resources; write no special functions.",
        ),
        Slide(
            title="Scope guards",
            text="RAII works for any clean-up, not just memory. A tiny struct that runs a lambda in its destructor guarantees the clean-up, however the scope is left.",
            code=r"""#include <iostream>
template <class F> struct Defer { F f; ~Defer() { f(); } };
int main() {
    {
        Defer d{[] { std::cout << "cleanup\n"; }};
        std::cout << "work\n";
    }
    std::cout << "done\n";
}""",
            output="work\ncleanup\ndone",
            point="Destructors make clean-up automatic.",
        ),
    ),
)
