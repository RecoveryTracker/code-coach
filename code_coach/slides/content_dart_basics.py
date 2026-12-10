"""Dart Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code` with
`dart run main.dart` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="dart-basics",
    title="Dart Basics",
    language="dart",
    blurb="main and print, var, final and const, types and inference, int and double, / versus ~/, strings and "
    "interpolation, null safety, ?? and conversions.",
    slides=(
        Slide(
            title="Your first program",
            text="Every Dart program starts in main. print writes a line. This is the same Dart that Flutter apps are written in.",
            code=r"""void main() {
  print('Hello, Dart!');
}""",
            output="Hello, Dart!",
            point="main() is where every Dart program starts.",
        ),
        Slide(
            title="var, final and const",
            text="var can be reassigned. final is set once, at run time. const is fixed at compile time, which lets Flutter reuse widgets instead of rebuilding them.",
            code=r"""void main() {
  var count = 1;
  count++;
  final now = DateTime(2026, 1, 1).year;
  const pi = 3.14159;
  // pi = 3;  would not compile
  print('$count $now $pi');
}""",
            output="2 2026 3.14159",
            point="Prefer final; use const for compile-time constants.",
        ),
        Slide(
            title="Types and inference",
            text="Dart is statically typed. var infers the type from the value, and from then on the variable keeps that type.",
            code=r"""void main() {
  var name = 'Ada';        // String
  int age = 36;
  double price = 9.5;
  bool ready = true;
  print('$name $age $price $ready ${name.runtimeType}');
  // name = 42;  would not compile: name is a String
}""",
            output="Ada 36 9.5 true String",
            point="var infers once; the type never changes after.",
        ),
        Slide(
            title="String interpolation",
            text="$name puts a variable into a string, and ${expression} puts in any expression. Single and double quotes both work.",
            code=r"""void main() {
  final item = 'pen';
  final count = 4;
  print('$count ${item}s cost ${count * 2.5}');
  print("It's ${item.toUpperCase()} time");
}""",
            output="4 pens cost 10.0\nIt's PEN time",
            point="'$var' and '${expr}' build strings.",
        ),
        Slide(
            title="/ versus ~/",
            text="/ always gives a double, even for two ints. ~/ is integer division and % the remainder.",
            code=r"""void main() {
  print(7 / 2);
  print(7 ~/ 2);
  print(7 % 2);
  print(6 / 2);
}""",
            output="3.5\n3\n1\n3.0",
            point="/ gives a double; ~/ gives an int.",
        ),
        Slide(
            title="Strings",
            text="Strings are immutable objects with many methods. Positions count from 0, and substring(a, b) stops before b.",
            code=r"""void main() {
  const s = 'Hello';
  print(s.length);
  print(s.substring(1, 3));
  print(s.contains('ell'));
  print(s * 2);
  print('  hi  '.trim() + '|');
}""",
            output="5\nel\ntrue\nHelloHello\nhi|",
            point="Strings are immutable; methods return new strings.",
        ),
        Slide(
            title="Multi-line strings",
            text="Triple quotes make a string that spans lines. A raw string, r'...', treats backslashes as plain characters.",
            code=r"""void main() {
  const poem = '''
Roses are red,
  violets are blue''';
  print(poem);
  print(r'C:\new\table');
}""",
            output="Roses are red,\n  violets are blue\nC:\\new\\table",
            point="''' for multi-line; r'' for raw strings.",
        ),
        Slide(
            title="Null safety",
            text="A plain String can never be null. Add ? to the type, String?, to allow null; then Dart makes you check before using it.",
            code=r"""void main() {
  String name = 'Ada';
  String? nickname;            // null by default
  print(nickname);
  nickname = 'Ace';
  print(nickname.length);      // safe now: Dart knows it is not null
  // name = null;  would not compile
  print(name);
}""",
            output="null\n3\nAda",
            point="T? allows null; plain T never holds null.",
        ),
        Slide(
            title="?? and ?.",
            text="a ?? b gives b when a is null. a?.b gives null instead of crashing when a is null. ??= assigns only if the target is still null, handy for caches.",
            code=r"""String? find(String key) => key == 'x' ? 'found' : null;
void main() {
  final missing = find('y');
  print(missing ?? 'default');
  print(missing?.length);
  final cache = <String, int>{};
  cache['a'] ??= 1;
  cache['a'] ??= 2;
  print(cache);
}""",
            output="default\nnull\n{a: 1}",
            point="?? for defaults, ?. for safe access, ??= to fill once.",
        ),
        Slide(
            title="The ! operator",
            text="value! tells Dart 'this is not null, trust me'. If you are wrong, the program throws. Prefer a check or ?? instead.",
            code=r"""String? lookup(String key) => key == 'a' ? 'hi' : null;
void main() {
  print(lookup('a')!.toUpperCase());
  try {
    print(lookup('z')!.length);
  } on TypeError {
    print('null check failed');
  }
}""",
            output="HI\nnull check failed",
            point="! throws on null: use it rarely and deliberately.",
        ),
        Slide(
            title="Converting text and numbers",
            text="int.parse throws on bad text; int.tryParse returns null instead, which pairs nicely with ??. toString and toStringAsFixed go the other way.",
            code=r"""void main() {
  print(int.parse('42') + 1);
  print(int.tryParse('abc') ?? 0);
  print(double.parse('2.5') * 2);
  print(3.14159.toStringAsFixed(2));
  print(7.toString() + '!');
}""",
            output="43\n0\n5.0\n3.14\n7!",
            point="tryParse + ?? handles bad input without exceptions.",
        ),
        Slide(
            title="int and double",
            text="int is for whole numbers and double for decimals; both are subtypes of num. Decimals are binary fractions, so 0.1 + 0.2 is not exactly 0.3.",
            code=r"""void main() {
  num x = 3;
  x = x + 0.5;
  print(x);
  print(0.1 + 0.2);
  print((0.1 + 0.2).toStringAsFixed(2));
  print(10.isEven);
}""",
            output="3.5\n0.30000000000000004\n0.30\ntrue",
            point="Round decimals for display; never compare them with ==.",
        ),
    ),
)
