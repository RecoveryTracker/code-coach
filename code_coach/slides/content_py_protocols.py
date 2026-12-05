"""Protocols and ABCs: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 63

DECK = Deck(
    id="py-protocols",
    title="Protocols and ABCs",
    language="python",
    blurb="Duck typing, abstract base classes, typing.Protocol and the collections.abc family.",
    slides=(
        Slide(
            title="Duck typing",
            text="Python does not ask what class an object is, only whether it can do what you need. If it has a speak method, it can be used where a speaker is wanted.",
            code=r"""class Duck:
    def speak(self):
        return "quack"
class Robot:
    def speak(self):
        return "beep"
for thing in (Duck(), Robot()):
    print(thing.speak())""",
            output="quack\nbeep",
            point="If it walks like a duck and quacks like a duck, treat it as one.",
        ),
        Slide(
            title="ABC and @abstractmethod",
            text="An abstract base class lists methods its children must provide. Trying to create an instance of the base itself raises TypeError.",
            code=r"""from abc import ABC, abstractmethod
class Shape(ABC):
    @abstractmethod
    def area(self): ...
try:
    Shape()
except TypeError:
    print("TypeError")""",
            output="TypeError",
            point="Abstract methods turn a forgotten method into an early, clear error.",
        ),
        Slide(
            title="A concrete subclass",
            text="A subclass that implements every abstract method can be created normally. One that leaves any out stays abstract.",
            code=r"""from abc import ABC, abstractmethod
class Shape(ABC):
    @abstractmethod
    def area(self): ...
class Square(Shape):
    def __init__(self, s):
        self.s = s
    def area(self):
        return self.s ** 2
print(Square(3).area())""",
            output="9",
            point="Fill in every @abstractmethod and the class is ready to use.",
        ),
        Slide(
            title="Abstract properties",
            text="Stack @property over @abstractmethod to require an attribute-like value. The child supplies it with its own property.",
            code=r"""from abc import ABC, abstractmethod
class Named(ABC):
    @property
    @abstractmethod
    def name(self): ...
class Cat(Named):
    @property
    def name(self):
        return "Tom"
print(Cat().name)""",
            output="Tom",
            point="Put @property outermost, @abstractmethod just below it.",
        ),
        Slide(
            title="typing.Protocol: structural typing",
            text="A Protocol describes the methods an object needs. Any class with those methods fits, with no inheritance. Type checkers use it; Python itself does not enforce it.",
            code=r"""from typing import Protocol
class Greeter(Protocol):
    def greet(self) -> str: ...
class English:
    def greet(self) -> str:
        return "hello"
def welcome(g: Greeter):
    print(g.greet())
welcome(English())""",
            output="hello",
            point="English never mentions Greeter, yet it fits.",
        ),
        Slide(
            title="@runtime_checkable and isinstance",
            text="Normally a Protocol is only for type checkers. Adding @runtime_checkable lets isinstance test whether an object has the methods; it checks names only, not signatures.",
            code=r"""from typing import Protocol, runtime_checkable
@runtime_checkable
class Closer(Protocol):
    def close(self) -> None: ...
class F:
    def close(self): ...
print(isinstance(F(), Closer))
print(isinstance(3, Closer))""",
            output="True\nFalse",
            point="isinstance with a protocol asks 'has these methods?'.",
        ),
        Slide(
            title="collections.abc isinstance checks",
            text="collections.abc names the standard behaviours: Iterable, Sequence, Mapping and more. isinstance asks whether an object behaves that way.",
            code=r"""from collections.abc import Iterable, Sequence, Mapping
print(isinstance([1], Sequence), isinstance("ab", Sequence))
print(isinstance({}, Mapping), isinstance({}, Sequence))
print(isinstance(iter([]), Iterable), isinstance(5, Iterable))""",
            output="True True\nTrue False\nTrue False",
            point="A str is a Sequence; a dict is a Mapping but not a Sequence.",
        ),
        Slide(
            title="Inherit Sequence, get methods free",
            text="Inherit from collections.abc.Sequence and write only __len__ and __getitem__. You get index, count, in, iteration and reversed without writing them.",
            code=r"""from collections.abc import Sequence
class Row(Sequence):
    def __init__(self, *v):
        self.v = v
    def __len__(self):
        return len(self.v)
    def __getitem__(self, i):
        return self.v[i]
r = Row(5, 7, 5)
print(r.index(7), r.count(5), 7 in r)""",
            output="1 2 True",
            point="Two methods in, a dozen out: that is what mixin methods in an ABC give you.",
        ),
        Slide(
            title="Sized and Container",
            text="Sized means has len(); Container means supports the in operator. These ABCs recognise any class with the right method, even one that never inherited from them.",
            code=r"""from collections.abc import Sized, Container
class Box:
    def __len__(self):
        return 2
    def __contains__(self, x):
        return x == "k"
b = Box()
print(isinstance(b, Sized), isinstance(b, Container))
print(len(b), "k" in b, "z" in b)""",
            output="True True\n2 True False",
            point="Single-method ABCs like Sized check for the method, not the ancestry.",
        ),
        Slide(
            title="A half-done subclass stays abstract",
            text="Every abstract method must be replaced. A subclass that implements only some still carries the rest, and creating it fails. The names are kept in __abstractmethods__.",
            code=r"""from abc import ABC, abstractmethod
class Tool(ABC):
    @abstractmethod
    def run(self): ...
    @abstractmethod
    def stop(self): ...
class Half(Tool):
    def run(self):
        return 1
print(sorted(Half.__abstractmethods__))""",
            output="['stop']",
            point="The error comes when you create the object, not when you define the class.",
        ),
        Slide(
            title="Ask for what you need",
            text="Annotate a parameter with the smallest behaviour you use. If you only loop over it, say Iterable, and lists, tuples and generators all work.",
            code=r"""from collections.abc import Iterable
def total(xs: Iterable[int]) -> int:
    return sum(xs)
print(total([1, 2]))
print(total((3, 4)))
print(total(n for n in range(3)))""",
            output="3\n7\n3",
            point="A narrow type for inputs makes a function easy to reuse.",
        ),
        Slide(
            title="Protocols fit classes you did not write",
            text="With a protocol you do not need to edit or subclass someone else's class. The standard library's StringIO already has read, so it matches. A plain function has no read.",
            code=r"""import io
from typing import Protocol, runtime_checkable
@runtime_checkable
class HasRead(Protocol):
    def read(self, n=-1): ...
print(isinstance(io.StringIO("x"), HasRead))
print(isinstance(open, HasRead))""",
            output="True\nFalse",
            point="Structural typing works with any code, including code you cannot change.",
        ),
        Slide(
            title="ABC registration with register",
            text="register declares a class a virtual child of an ABC without inheriting. isinstance and issubclass then say yes, but no methods are inherited or checked.",
            code=r"""from abc import ABC
class Drawable(ABC): pass
class Legacy: pass
print(isinstance(Legacy(), Drawable))
Drawable.register(Legacy)
print(isinstance(Legacy(), Drawable))
print(issubclass(Legacy, Drawable))""",
            output="False\nTrue\nTrue",
            point="register is a promise: Python takes your word for it.",
        ),
        Slide(
            title="Mixins add one behaviour",
            text="A mixin is a small class meant to be listed beside a real base, adding methods and little else. Python finds methods by walking the method resolution order from left to right.",
            code=r"""class LabelMixin:
    def label(self):
        return f"{type(self).__name__}:{self.name}"
class Base:
    def __init__(self, name):
        self.name = name
class Item(LabelMixin, Base): pass
print(Item("pen").label())
print([c.__name__ for c in Item.__mro__])""",
            output="Item:pen\n['Item', 'LabelMixin', 'Base', 'object']",
            point="Put mixins first in the base list; they usually have no __init__.",
        ),
        Slide(
            title="The iterator protocol, recapped",
            text="An iterator is any object with __iter__ returning itself and __next__ returning the next value, then raising StopIteration. That is all a for loop and list() need.",
            code=r"""class Down:
    n = 3
    def __iter__(self):
        return self
    def __next__(self):
        if self.n == 0:
            raise StopIteration
        self.n -= 1
        return self.n
print(list(Down()))""",
            output="[2, 1, 0]",
            point="Iteration is a protocol: two methods and a StopIteration.",
        ),
    ),
)
