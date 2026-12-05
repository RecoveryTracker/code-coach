"""Dataclasses in Depth: a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` for real and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

ORDER = 62

DECK = Deck(
    id="py-dataclasses",
    title="Dataclasses in Depth",
    language="python",
    blurb="What @dataclass writes for you and the options that shape it: defaults, ordering, freezing, slots and more.",
    slides=(
        Slide(
            title="What @dataclass writes for you",
            text="From a few annotated fields, @dataclass generates __init__, __repr__ and __eq__. The repr shows the class name and every field.",
            code=r"""from dataclasses import dataclass
@dataclass
class Point:
    x: int
    y: int = 0
print(Point(1, 2))
print(Point(1) == Point(1, 0))""",
            output="Point(x=1, y=2)\nTrue",
            point="Two instances are equal when their fields are equal.",
        ),
        Slide(
            title="default_factory for lists",
            text="A mutable default such as [] is refused with ValueError, because every instance would share it. field(default_factory=list) builds a fresh list for each one.",
            code=r"""from dataclasses import dataclass, field
@dataclass
class Bag:
    items: list = field(default_factory=list)
a, b = Bag(), Bag()
a.items.append(1)
print(a, b)""",
            output="Bag(items=[1]) Bag(items=[])",
            point="Use default_factory for lists, dicts and sets.",
        ),
        Slide(
            title="field(repr=False)",
            text="field() tunes one attribute. repr=False keeps it out of the printed text, which is handy for secrets and long values.",
            code=r"""from dataclasses import dataclass, field
@dataclass
class User:
    name: str
    token: str = field(repr=False)
print(User("ann", "s3cret"))""",
            output="User(name='ann')",
            point="A field hidden from repr is still stored and still compared.",
        ),
        Slide(
            title="order=True",
            text="order=True adds <, <=, > and >=. Instances compare field by field in the order the fields are written, like tuples.",
            code=r"""from dataclasses import dataclass
@dataclass(order=True)
class V:
    major: int
    minor: int
print(V(1, 2) < V(1, 10))
print(sorted([V(2, 0), V(1, 5), V(1, 2)]))""",
            output="True\n[V(major=1, minor=2), V(major=1, minor=5), V(major=2, minor=0)]",
            point="Field order decides sorting, so write the most important field first.",
        ),
        Slide(
            title="frozen=True",
            text="A frozen dataclass cannot be changed after it is made. Assigning to a field raises FrozenInstanceError.",
            code=r"""from dataclasses import dataclass
@dataclass(frozen=True)
class P:
    x: int
p = P(1)
try:
    p.x = 5
except Exception as e:
    print(type(e).__name__)
print(p)""",
            output="FrozenInstanceError\nP(x=1)",
            point="Frozen means read-only: build a new instance instead of editing.",
        ),
        Slide(
            title="__post_init__: derived fields",
            text="__post_init__ runs right after the generated __init__. A field with init=False is not a parameter, so you compute it there.",
            code=r"""from dataclasses import dataclass, field
@dataclass
class Box:
    w: int
    h: int
    area: int = field(init=False)
    def __post_init__(self):
        self.area = self.w * self.h
print(Box(3, 4))""",
            output="Box(w=3, h=4, area=12)",
            point="__post_init__ is the place for values computed from other fields.",
        ),
        Slide(
            title="__post_init__: validation",
            text="Raise from __post_init__ to refuse bad data, so an invalid object can never exist.",
            code=r"""from dataclasses import dataclass
@dataclass
class Age:
    years: int
    def __post_init__(self):
        if self.years < 0:
            raise ValueError("negative age")
try:
    Age(-1)
except ValueError as e: print(e)""",
            output="negative age",
            point="Validate in __post_init__ and every instance is known to be good.",
        ),
        Slide(
            title="slots=True",
            text="slots=True (Python 3.10+) stores fields in fixed slots instead of a per-object dict. Instances use less memory and refuse new attributes.",
            code=r"""from dataclasses import dataclass
@dataclass(slots=True)
class P:
    x: int
p = P(1)
try:
    p.y = 2
except AttributeError:
    print("no new attributes")
print(hasattr(p, "__dict__"))""",
            output="no new attributes\nFalse",
            point="slots=True catches typos like p.z = 1 and saves memory.",
        ),
        Slide(
            title="kw_only=True",
            text="kw_only=True (3.10+) makes every field keyword-only. Calls read clearly, and field order no longer limits which fields can have defaults.",
            code=r"""from dataclasses import dataclass
@dataclass(kw_only=True)
class Opt:
    name: str
    size: int = 1
print(Opt(name="a", size=3))
try:
    Opt("a")
except TypeError:
    print("TypeError")""",
            output="Opt(name='a', size=3)\nTypeError",
            point="With kw_only a positional call is refused.",
        ),
        Slide(
            title="asdict and astuple",
            text="asdict turns an instance into a dict, and astuple into a tuple. Both reach into nested dataclasses and convert them too.",
            code=r"""from dataclasses import dataclass, asdict, astuple
@dataclass
class P:
    x: int
    y: int
p = P(1, 2)
print(asdict(p))
print(astuple(p))""",
            output="{'x': 1, 'y': 2}\n(1, 2)",
            point="asdict is the quick way to get a dataclass ready for JSON.",
        ),
        Slide(
            title="replace: a changed copy",
            text="replace makes a new instance with some fields changed. It is the natural way to update a frozen dataclass.",
            code=r"""from dataclasses import dataclass, replace
@dataclass(frozen=True)
class P:
    x: int
    y: int
a = P(1, 2)
b = replace(a, y=9)
print(a, b)""",
            output="P(x=1, y=2) P(x=1, y=9)",
            point="replace never edits the original.",
        ),
        Slide(
            title="Inheritance",
            text="A dataclass can inherit from another; the child's fields come after the parent's. Instances of different classes are never equal, even with the same field values.",
            code=r"""from dataclasses import dataclass
@dataclass
class Animal:
    name: str
@dataclass
class Dog(Animal):
    tricks: int = 0
print(Dog("Rex", 3))
print(Dog("Rex") == Animal("Rex"))""",
            output="Dog(name='Rex', tricks=3)\nFalse",
            point="Parent fields come first, so a parent field without a default cannot follow a child default.",
        ),
        Slide(
            title="Dataclass versus namedtuple",
            text="A namedtuple is a real tuple, so it equals a plain tuple and can be unpacked. A dataclass is a normal class: it is not a tuple, but it can be changed and can carry methods.",
            code=r"""from collections import namedtuple
from dataclasses import dataclass
NT = namedtuple("NT", "x y")
@dataclass
class DC:
    x: int
    y: int
print(NT(1, 2) == (1, 2), DC(1, 2) == (1, 2))""",
            output="True False",
            point="Pick namedtuple for a light fixed record, dataclass for anything richer.",
        ),
        Slide(
            title="InitVar: input that is not stored",
            text="InitVar marks a value that is passed to __init__ and __post_init__ but is not kept as a field. It does not show in the repr.",
            code=r"""from dataclasses import dataclass, InitVar
@dataclass
class User:
    name: str
    password: InitVar[str]
    def __post_init__(self, password):
        self.hashed = len(password) * "*"
u = User("ann", "abc")
print(u)
print(u.hashed)""",
            output="User(name='ann')\n***",
            point="InitVar is for one-time inputs such as a password or a seed.",
        ),
        Slide(
            title="Frozen dataclass as a dict key",
            text="By default a dataclass that defines equality is not hashable, so it cannot be a dict key. frozen=True makes it hashable, and equal instances find the same entry.",
            code=r"""from dataclasses import dataclass
@dataclass(frozen=True)
class Pt:
    x: int
    y: int
seen = {Pt(1, 2): "start"}
print(seen[Pt(1, 2)])
print(hash(Pt(1, 2)) == hash(Pt(1, 2)))""",
            output="start\nTrue",
            point="Use frozen=True for grid points and other keys.",
        ),
    ),
)
