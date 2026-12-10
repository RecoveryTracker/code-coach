"""this and Classes (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 62

DECK = Deck(
    id="js-classes",
    title="this and Classes",
    language="javascript",
    blurb="How this is decided, losing it and bind, call and apply, classes, private fields, static, extends and composition.",
    slides=(
        Slide(
            title="this in a method",
            text="When you call obj.method(), this inside the method is obj. It is set by how the function is called, not where it was written.",
            code=r"""const counter = {
  count: 0,
  inc() { this.count++; return this.count; },
};
console.log(counter.inc(), counter.inc());""",
            output="1 2",
            point="obj.method(): this is the object before the dot.",
        ),
        Slide(
            title="Losing this",
            text="Copy a method into a plain variable and call it, and there is no object before the dot. In a module this is then undefined, and the method crashes.",
            code=r"""const counter = {
  count: 0,
  inc() { this.count++; return this.count; },
};
const inc = counter.inc;
try { inc(); } catch (e) { console.log(e.name); }""",
            output="TypeError",
            point="A detached method has no this.",
        ),
        Slide(
            title="Fixing it with bind or an arrow",
            text="bind returns a copy of the function with this fixed for good. Or wrap the call in an arrow, so the method is still called with the dot.",
            code=r"""const counter = {
  count: 0,
  inc() { this.count++; return this.count; },
};
const bound = counter.inc.bind(counter);
const viaArrow = () => counter.inc();
console.log(bound(), viaArrow());""",
            output="1 2",
            point="Passing a method as a callback? bind it or wrap it.",
        ),
        Slide(
            title="Arrows borrow this",
            text="An arrow function has no this of its own: it uses the this of the code around it. That is why arrows are the natural choice for callbacks inside methods.",
            code=r"""const timer = {
  ticks: 0,
  run() {
    [1, 2, 3].forEach(() => { this.ticks++; });
    return this.ticks;
  },
};
console.log(timer.run());""",
            output="3",
            point="Inside a method, use arrows for callbacks that need this.",
        ),
        Slide(
            title="call and apply",
            text="call runs a function once with the this you give it, followed by its arguments. apply is the same, with the arguments in an array.",
            code=r"""function intro(greeting, end) {
  return `${greeting}, I'm ${this.name}${end}`;
}
const ada = { name: "Ada" };
console.log(intro.call(ada, "Hi", "!"));
console.log(intro.apply(ada, ["Hello", "."]));""",
            output="Hi, I'm Ada!\nHello, I'm Ada.",
            point="call and apply choose this for a single call.",
        ),
        Slide(
            title="Classes",
            text="A class is a blueprint. new runs the constructor to set up a fresh object, and every object made from it shares the class's methods.",
            code=r"""class Point {
  constructor(x, y) {
    this.x = x;
    this.y = y;
  }
  dist() { return Math.hypot(this.x, this.y); }
}
const p = new Point(3, 4);
console.log(p.dist(), p);""",
            output="5 Point { x: 3, y: 4 }",
            point="constructor sets the fields; methods use them through this.",
        ),
        Slide(
            title="Private fields and getters",
            text="A field starting with # can only be touched inside the class. A get method is read like a field, so callers can see the balance but not set it.",
            code=r"""class Account {
  #balance = 0;
  deposit(n) {
    if (n <= 0) throw new RangeError("positive only");
    this.#balance += n;
  }
  get balance() { return this.#balance; }
}
const a = new Account();
a.deposit(50); console.log(a.balance, Object.keys(a));""",
            output="50 []",
            point="# fields are truly private; getters expose them read-only.",
        ),
        Slide(
            title="Static methods",
            text="A static method belongs to the class itself, not to its objects. A common use is an extra, clearly named way to create one.",
            code=r"""class Temp {
  constructor(celsius) { this.celsius = celsius; }
  static fromF(f) { return new Temp(((f - 32) * 5) / 9); }
}
console.log(Temp.fromF(212).celsius);""",
            output="100",
            point="Static: called on the class, as Temp.fromF(...).",
        ),
        Slide(
            title="extends and super",
            text="extends makes a class that inherits another's methods. super.method() calls the parent's version, so the child can add to it instead of rewriting it.",
            code=r"""class Animal {
  constructor(name) { this.name = name; }
  speak() { return `${this.name} makes a sound`; }
}
class Dog extends Animal {
  speak() { return `${super.speak()}: woof`; }
}
console.log(new Dog("Rex").speak());""",
            output="Rex makes a sound: woof",
            point="super.method() reuses the parent's behaviour.",
        ),
        Slide(
            title="Underneath: prototypes",
            text="A class is a function, and its methods live on its prototype object. instanceof follows the chain of prototypes upward.",
            code=r"""class Animal {}
class Dog extends Animal {}
const d = new Dog();
console.log(d instanceof Dog, d instanceof Animal);
console.log(Object.getPrototypeOf(d) === Dog.prototype);
console.log(typeof Dog);""",
            output="true true\ntrue\nfunction",
            point="Classes are friendlier syntax over prototypes.",
        ),
        Slide(
            title="Methods are shared",
            text="Methods are stored once on the prototype, not copied into every object. A thousand objects still share one copy of each method.",
            code=r"""class Cat {
  meow() { return "meow"; }
}
const a = new Cat();
const b = new Cat();
console.log(a.meow === b.meow);
console.log(Object.hasOwn(a, "meow"));""",
            output="true\nfalse",
            point="Fields live on each object; methods live on the prototype.",
        ),
        Slide(
            title="Composition over inheritance",
            text="Deep class trees get rigid. Building objects from small pieces that each add one ability is often simpler, and the pieces can be mixed freely.",
            code=r"""const canFly = (o) => ({ ...o, fly: () => `${o.name} flies` });
const canSwim = (o) => ({ ...o, swim: () => `${o.name} swims` });
const duck = canSwim(canFly({ name: "Duck" }));
console.log(duck.fly(), "|", duck.swim());""",
            output="Duck flies | Duck swims",
            point="Prefer combining small abilities to deep inheritance.",
        ),
    ),
)
