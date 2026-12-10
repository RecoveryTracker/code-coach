"""Classes, Records and Patterns (Dart): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with `dart run main.dart` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="dart-classes",
    title="Classes, Records and Patterns",
    language="dart",
    blurb="Classes and this-constructors, private fields, getters, named and factory constructors, ==, inheritance, "
    "abstract interfaces, mixins, enhanced enums, sealed classes, extensions and copyWith.",
    slides=(
        Slide(
            title="A class",
            text="A class bundles fields and methods. this.name in the constructor's parameters assigns the field directly, which saves writing the assignment.",
            code=r"""class Dog {
  final String name;
  Dog(this.name);
  String speak() => '$name says woof';
}
void main() {
  print(Dog('Rex').speak());
}""",
            output="Rex says woof",
            point="Dog(this.name) declares and assigns in one go.",
        ),
        Slide(
            title="Private members and getters",
            text="A name starting with _ is private to its file. A getter, written with get, is read like a field but computed, so callers can read a value they cannot set.",
            code=r"""class Account {
  int _balance = 0;
  int get balance => _balance;
  void deposit(int n) {
    if (n <= 0) throw ArgumentError('positive only'); _balance += n;
  }
}
void main() => print((Account()..deposit(50)..deposit(25)).balance);""",
            output="75",
            point="_private fields with public getters guard your data.",
        ),
        Slide(
            title="Named and const constructors",
            text="A class can have several named constructors, ClassName.name, each a different way to create one. A const constructor lets identical objects be shared.",
            code=r"""class Point {
  final double x, y;
  const Point(this.x, this.y);
  const Point.origin() : x = 0, y = 0;
  Point.fromList(List<double> xs) : x = xs[0], y = xs[1];
  @override String toString() => 'Point($x, $y)';
}
void main() {
  print('${Point.origin()} ${Point.fromList([1, 2])} ${identical(const Point(1, 1), const Point(1, 1))}');
}""",
            output="Point(0.0, 0.0) Point(1.0, 2.0) true",
            point="Named constructors describe each way to build an object.",
        ),
        Slide(
            title="factory constructors",
            text="A factory constructor need not create a new object: it can return a cached one, or a subtype. It is often used to build objects from JSON.",
            code=r"""class User {
  final String name; final int age;
  User(this.name, this.age);
  factory User.fromJson(Map<String, Object?> json) =>
      User(json['name'] as String, json['age'] as int);
}
void main() {
  final u = User.fromJson({'name': 'Ada', 'age': 36});
  print('${u.name} ${u.age}');
}""",
            output="Ada 36",
            point="factory: a constructor that decides what to return.",
        ),
        Slide(
            title="== compares identity by default",
            text="Two objects with the same fields are not == unless the class overrides == and hashCode. Records get value equality automatically.",
            code=r"""class P { final int x; P(this.x); }
class Q {
  final int x; Q(this.x);
  @override bool operator ==(Object o) => o is Q && o.x == x;
  @override int get hashCode => x.hashCode;
}
void main() {
  print('${P(1) == P(1)} ${Q(1) == Q(1)} ${(1, 'a') == (1, 'a')}');
}""",
            output="false true true",
            point="Override == and hashCode together, or use a record.",
        ),
        Slide(
            title="Inheritance",
            text="extends inherits fields and methods. @override marks a replaced method, and super.name passes a parameter straight to the parent's constructor.",
            code=r"""class Animal {
  final String name;
  Animal(this.name);
  String speak() => '$name makes a sound';
}
class Cat extends Animal {
  Cat(super.name);
  @override String speak() => '$name meows';
}
void main() { Animal a = Cat('Tom'); print(a.speak()); }""",
            output="Tom meows",
            point="The object's real class picks the method that runs.",
        ),
        Slide(
            title="Abstract classes as interfaces",
            text="An abstract class can declare methods without bodies. Any class can implement it, and code can depend on the abstract type alone.",
            code=r"""abstract interface class Shape { double get area; }
class Square implements Shape {
  final double side; Square(this.side);
  @override double get area => side * side;
}
class Circle implements Shape {
  final double r; Circle(this.r);
  @override double get area => 3 * r * r;
}
void main() => print([Square(2), Circle(1)].map((s) => s.area).toList());""",
            output="[4.0, 3.0]",
            point="Depend on abstract types; swap implementations freely.",
        ),
        Slide(
            title="Mixins",
            text="A mixin is a bundle of methods that several unrelated classes can include with with. It shares behaviour without a deep inheritance tree.",
            code=r"""mixin Greets {
  String get name;
  String greet() => 'Hi, I am $name';
}
class Person with Greets { @override final String name; Person(this.name); }
class Robot with Greets { @override String get name => 'R2'; }
void main() {
  print(Person('Ada').greet());
  print(Robot().greet());
}""",
            output="Hi, I am Ada\nHi, I am R2",
            point="with Mixin adds shared behaviour to any class.",
        ),
        Slide(
            title="Enhanced enums",
            text="Dart enums can have fields, constructors and methods, so data about each case lives with the case itself.",
            code=r"""enum Planet {
  mercury(0.38), earth(1.0), mars(0.38);
  const Planet(this.gravity);
  final double gravity;
  double weigh(double kg) => kg * gravity;
}
void main() {
  print('${Planet.mars.name} ${Planet.mars.weigh(100)} ${Planet.values.length}');
}""",
            output="mars 38.0 3",
            point="Enums can carry data and behaviour.",
        ),
        Slide(
            title="Sealed classes",
            text="A sealed class's subtypes must all be in the same file, so the compiler knows the complete list. A switch over it needs no default, and a missing case is an error.",
            code=r"""sealed class Result {}
class Ok extends Result { final int value; Ok(this.value); }
class Err extends Result { final String message; Err(this.message); }
String show(Result r) => switch (r) {
      Ok(:final value) => 'ok $value',
      Err(:final message) => 'error: $message',
    };
void main() {
  print('${show(Ok(42))} | ${show(Err('offline'))}');
}""",
            output="ok 42 | error: offline",
            point="sealed + switch: the compiler checks every case.",
        ),
        Slide(
            title="Extension methods",
            text="An extension adds methods to an existing type, even one you did not write, like String or int.",
            code=r"""extension on String {
  String get capitalised => isEmpty ? this : this[0].toUpperCase() + substring(1);
  bool get isBlank => trim().isEmpty;
}
void main() {
  print('ada lovelace'.capitalised);
  print('   '.isBlank);
}""",
            output="Ada lovelace\ntrue",
            point="extension adds helpers to types you do not own.",
        ),
        Slide(
            title="Immutable data and copyWith",
            text="Flutter state is usually immutable: to change something, make a copy with the new value. A copyWith method is the standard way to do it.",
            code=r"""class Settings {
  final bool dark; final int fontSize;
  const Settings({this.dark = false, this.fontSize = 14});
  Settings copyWith({bool? dark, int? fontSize}) =>
      Settings(dark: dark ?? this.dark, fontSize: fontSize ?? this.fontSize);
}
void main() {
  const a = Settings(); final b = a.copyWith(dark: true);
  print('${a.dark} ${b.dark} ${b.fontSize}');
}""",
            output="false true 14",
            point="Change immutable objects by copying them with copyWith.",
        ),
    ),
)
