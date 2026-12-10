"""Functions (Dart): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code`
with `dart run main.dart` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="dart-functions",
    title="Functions",
    language="dart",
    blurb="Declaring functions, arrow syntax, named and required parameters, optional positional ones, functions as "
    "values, closures, tear-offs, typedefs, records as results and recursion.",
    slides=(
        Slide(
            title="Declaring a function",
            text="A function names its return type, its name and its typed parameters. void means it returns nothing useful.",
            code=r"""int square(int n) {
  return n * n;
}
void main() {
  print(square(5));
}""",
            output="25",
            point="ReturnType name(Type param) { ... }",
        ),
        Slide(
            title="Arrow functions",
            text="=> expr is shorthand for { return expr; }. It suits one-line functions, and you will see it everywhere in Flutter code.",
            code=r"""int square(int n) => n * n;
bool isAdult(int age) => age >= 18;
void main() {
  print('${square(6)} ${isAdult(15)}');
}""",
            output="36 false",
            point="=> expression replaces { return expression; }",
        ),
        Slide(
            title="Named parameters",
            text="Parameters in {braces} are passed by name, in any order. required makes one compulsory; others may have defaults. Flutter widgets use this style throughout.",
            code=r"""String greet({required String name, String greeting = 'Hello'}) =>
    '$greeting, $name!';
void main() {
  print(greet(name: 'Ada'));
  print(greet(greeting: 'Hi', name: 'Linus'));
}""",
            output="Hello, Ada!\nHi, Linus!",
            point="{required T name} makes call sites self-describing.",
        ),
        Slide(
            title="Optional positional parameters",
            text="Parameters in [square brackets] may be left off from the end. Without a default, their type must allow null.",
            code=r"""String label(String name, [String? title, int times = 1]) =>
    (title == null ? name : '$title $name') * times;
void main() {
  print(label('Ada'));
  print(label('Ada', 'Dr'));
  print(label('Ada', null, 2));
}""",
            output="Ada\nDr Ada\nAdaAda",
            point="[Type? param] is optional by position.",
        ),
        Slide(
            title="Functions are values",
            text="A function can be stored in a variable, passed to another function, and returned from one. The type int Function(int) describes it.",
            code=r"""int applyTwice(int Function(int) f, int x) => f(f(x));
void main() {
  int addThree(int n) => n + 3;
  final twice = (int n) => n * 2;
  print(applyTwice(addThree, 1));
  print(applyTwice(twice, 5));
}""",
            output="7\n20",
            point="Pass functions to functions for flexible behaviour.",
        ),
        Slide(
            title="Anonymous functions",
            text="A function without a name, (params) { ... } or (params) => ..., is often passed straight into another call, such as forEach or where.",
            code=r"""void main() {
  final names = ['Ada', 'Linus', 'Grace'];
  names.where((n) => n.length == 5).forEach((n) {
    print('five letters: $n');
  });
}""",
            output="five letters: Linus\nfive letters: Grace",
            point="(x) => ... writes a quick function inline.",
        ),
        Slide(
            title="Closures",
            text="A function captures the variables around it and keeps them alive. Each call to makeCounter makes a separate count.",
            code=r"""int Function() makeCounter() {
  var count = 0;
  return () => ++count;
}
void main() {
  final a = makeCounter(), b = makeCounter();
  print('${a()} ${a()} ${b()}');
}""",
            output="1 2 1",
            point="Closures carry their own captured variables.",
        ),
        Slide(
            title="Tear-offs",
            text="Writing a function or method's name without brackets passes the function itself. print, int.parse and String methods can all be passed this way.",
            code=r"""void main() {
  final nums = ['3', '1', '2'].map(int.parse).toList();
  nums.sort();
  nums.forEach(print);
}""",
            output="1\n2\n3",
            point="map(int.parse) passes the function, no lambda needed.",
        ),
        Slide(
            title="typedef names a function type",
            text="A typedef gives a long function type a short, meaningful name, which makes signatures easier to read.",
            code=r"""typedef Validator = String? Function(String value);
String? notEmpty(String v) => v.isEmpty ? 'required' : null;
String? shortEnough(String v) => v.length > 5 ? 'too long' : null;
void main() {
  final List<Validator> checks = [notEmpty, shortEnough];
  for (final input in ['', 'Ada', 'Grace Hopper']) {
    print(checks.map((c) => c(input)).whereType<String>().toList());
  }
}""",
            output="[required]\n[]\n[too long]",
            point="typedef Name = Type Function(...); for readable signatures.",
        ),
        Slide(
            title="Returning several values",
            text="A record, written in round brackets, bundles several values without declaring a class. A pattern unpacks it straight into variables.",
            code=r"""(int, int) divmod(int a, int b) => (a ~/ b, a % b);
({double min, double max}) range(List<double> xs) =>
    (min: xs.reduce((a, b) => a < b ? a : b), max: xs.reduce((a, b) => a > b ? a : b));
void main() {
  final (q, r) = divmod(17, 5);
  final (:min, :max) = range([3, 9.5, 1]);
  print('$q $r $min $max');
}""",
            output="3 2 1.0 9.5",
            point="Return a record; unpack it with a pattern.",
        ),
        Slide(
            title="Recursion",
            text="A function can call itself on a smaller problem. It needs a base case that stops the calls.",
            code=r"""int fib(int n) => n < 2 ? n : fib(n - 1) + fib(n - 2);
int sumDigits(int n) => n < 10 ? n : n % 10 + sumDigits(n ~/ 10);
void main() {
  print([for (var i = 0; i < 10; i++) fib(i)]);
  print(sumDigits(2026));
}""",
            output="[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n10",
            point="Every recursive function needs a base case.",
        ),
        Slide(
            title="Generic functions",
            text="A type parameter <T> lets one function work with any type while keeping it checked. The result has the same type you passed in.",
            code=r"""T firstOr<T>(List<T> items, T fallback) => items.isEmpty ? fallback : items.first;
void main() {
  final n = firstOr([4, 5], 0);         // int
  final s = firstOr(<String>[], 'none'); // String
  print('$n $s ${n.runtimeType}');
}""",
            output="4 none int",
            point="<T> keeps a function general but type-safe.",
        ),
    ),
)
