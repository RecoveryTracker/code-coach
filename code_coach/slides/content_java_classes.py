"""Methods and Classes (Java): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` as a Java 25 compact source file (`java Main.java`) and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="java-classes",
    title="Methods and Classes",
    language="java",
    blurb="Methods, overloading, pass-by-value, classes and constructors, private fields, toString, static, records, "
    "inheritance, interfaces and equals.",
    slides=(
        Slide(
            title="Methods",
            text="A method declares its return type, its name and its typed parameters. return hands the result back; void means it returns nothing.",
            code=r"""int square(int n) {
    return n * n;
}
void main() {
    IO.println(square(5));
}""",
            output="25",
            point="ReturnType name(Type param) { ... }",
        ),
        Slide(
            title="Overloading",
            text="Several methods can share a name if their parameter types differ. Java picks the one that matches the arguments.",
            code=r"""String describe(int n) { return "number " + n; }
String describe(String s) { return "text " + s; }
void main() {
    IO.println(describe(5));
    IO.println(describe("hi"));
}""",
            output="number 5\ntext hi",
            point="Same name, different parameter types: overloading.",
        ),
        Slide(
            title="Java passes by value",
            text="A method gets a copy of each argument. Changing a copied int does nothing outside. An object argument is a copied reference, so changes made through it are seen by the caller.",
            code=r"""void bump(int n) { n++; }
void grow(List<Integer> xs) { xs.add(99); }
void main() {
    int a = 1;
    bump(a);
    var list = new ArrayList<>(List.of(1));
    grow(list);
    IO.println(a + " " + list);
}""",
            output="1 [1, 99]",
            point="Primitives are copied; objects are shared through copied references.",
        ),
        Slide(
            title="A class",
            text="A class bundles fields (data) with methods (behaviour). The constructor sets up each new object, and this.name means this object's own field.",
            code=r"""class Dog {
    String name;
    Dog(String name) { this.name = name; }
    String speak() { return name + " says woof"; }
}
void main() {
    IO.println(new Dog("Rex").speak());
}""",
            output="Rex says woof",
            point="new runs the constructor and returns a fresh object.",
        ),
        Slide(
            title="private fields guard data",
            text="Making a field private means only the class's own methods can touch it. They can then check every change, so the data can never be put into a bad state.",
            code=r"""class Account {
    private int balance;
    void deposit(int n) {
        if (n <= 0) throw new IllegalArgumentException("positive only");
        balance += n;
    }
    int balance() { return balance; }
}
void main() { var a = new Account(); a.deposit(50); IO.println(a.balance()); }""",
            output="50",
            point="private fields + checking methods = encapsulation.",
        ),
        Slide(
            title="toString",
            text="Printing an object calls its toString method. The default prints the class name and a hash code; override it to print something useful.",
            code=r"""class Point {
    int x, y;
    Point(int x, int y) { this.x = x; this.y = y; }
    @Override public String toString() { return "(" + x + ", " + y + ")"; }
}
void main() {
    IO.println(new Point(1, 2));
}""",
            output="(1, 2)",
            point="Override toString so your objects print readably.",
        ),
        Slide(
            title="static belongs to the class",
            text="A static field is shared by the whole class rather than stored in each object. Here every new Counter bumps the one shared count.",
            code=r"""class Counter {
    static int made = 0;
    final int id;
    Counter() { made++; id = made; }
}
void main() {
    new Counter();
    var c = new Counter();
    IO.println(c.id + " of " + Counter.made);
}""",
            output="2 of 2",
            point="static: one copy for the class; otherwise one per object.",
        ),
        Slide(
            title="Records",
            text="A record is a class for plain data. One line gives a constructor, read methods, toString, equals and hashCode. Its fields cannot be changed.",
            code=r"""record Point(int x, int y) {}
void main() {
    var p = new Point(3, 4);
    IO.println(p);
    IO.println(p.x());
    IO.println(p.equals(new Point(3, 4)));
}""",
            output="Point[x=3, y=4]\n3\ntrue",
            point="Use a record for data carriers: less code, fewer bugs.",
        ),
        Slide(
            title="Records can check their data",
            text="A compact constructor runs on every new record and can reject bad values. Records can also have ordinary methods.",
            code=r"""record Range(int lo, int hi) {
    Range { if (lo > hi) throw new IllegalArgumentException("lo > hi"); }
    int length() { return hi - lo; }
}
void main() {
    IO.println(new Range(2, 7).length());
    try { new Range(5, 1); }
    catch (IllegalArgumentException e) { IO.println(e.getMessage()); }
}""",
            output="5\nlo > hi",
            point="Validate in the compact constructor; bad records never exist.",
        ),
        Slide(
            title="Inheritance",
            text="extends makes a subclass that inherits fields and methods. @Override replaces a method, and the object's real class decides which version runs.",
            code=r"""class Animal {
    final String name;
    Animal(String name) { this.name = name; }
    String speak() { return name + " makes a sound"; }
}
class Cat extends Animal {
    Cat(String name) { super(name); }
    @Override String speak() { return name + " meows"; }
}
void main() { Animal a = new Cat("Tom"); IO.println(a.speak()); }""",
            output="Tom meows",
            point="The object's actual class picks the method that runs.",
        ),
        Slide(
            title="Interfaces",
            text="An interface lists methods a class promises to provide. Code written against the interface works with every class that implements it.",
            code=r"""interface Shape { double area(); }
record Circle(double r) implements Shape {
    public double area() { return Math.PI * r * r; }
}
record Square(double s) implements Shape {
    public double area() { return s * s; }
}
void main() {
    for (Shape s : List.of(new Circle(1), new Square(2))) IO.println("%.2f".formatted(s.area()));
}""",
            output="3.14\n4.00",
            point="Program to interfaces, not to particular classes.",
        ),
        Slide(
            title="equals and hashCode",
            text="A plain class inherits equals from Object, which means 'same object'. Two equal-looking objects are then different, even in a HashSet. Records compare by value.",
            code=r"""class P { int x; P(int x) { this.x = x; } }
record R(int x) {}
void main() {
    IO.println(new P(1).equals(new P(1)));
    IO.println(new HashSet<>(List.of(new P(1), new P(1))).size());
    IO.println(new HashSet<>(List.of(new R(1), new R(1))).size());
}""",
            output="false\n2\n1",
            point="Need value equality? Use a record, or override equals AND hashCode.",
        ),
    ),
)
