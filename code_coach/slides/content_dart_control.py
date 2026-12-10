"""Decisions and Loops (Dart): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with `dart run main.dart` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="dart-control",
    title="Decisions and Loops",
    language="dart",
    blurb="if/else, the ternary, switch statements and expressions, patterns with guards, for, for-in, while, "
    "do-while, break and continue, labels and FizzBuzz.",
    slides=(
        Slide(
            title="if / else",
            text="The first condition that is true runs. Conditions must be real bools: Dart has no truthy numbers or strings.",
            code=r"""void main() {
  final temp = 25;
  if (temp > 30) {
    print('hot');
  } else if (temp > 20) {
    print('warm');
  } else {
    print('cold');
  }
}""",
            output="warm",
            point="Conditions must be bool; 0 and '' are not false.",
        ),
        Slide(
            title="The ternary",
            text="condition ? a : b picks one of two values. In Flutter it often chooses between two widgets.",
            code=r"""void main() {
  final n = 7;
  final kind = n.isEven ? 'even' : 'odd';
  print('$n is $kind');
}""",
            output="7 is odd",
            point="cond ? a : b chooses a value.",
        ),
        Slide(
            title="switch statements",
            text="Since Dart 3 a switch case does not fall through, so no break is needed. Several values can share a case with ||.",
            code=r"""void main() {
  const day = 'sat';
  switch (day) {
    case 'sat' || 'sun': print('weekend');
    case 'fri': print('almost');
    default: print('weekday');
  }
}""",
            output="weekend",
            point="Dart 3 switch cases never fall through.",
        ),
        Slide(
            title="switch expressions",
            text="A switch expression produces a value. Each case is pattern => value, and _ matches anything else.",
            code=r"""void main() {
  for (final score in [95, 84, 40]) {
    final grade = switch (score) {
      >= 90 => 'A',
      >= 80 => 'B',
      _ => 'C or below',
    };
    print('$score: $grade');
  }
}""",
            output="95: A\n84: B\n40: C or below",
            point="switch (x) { pattern => value, _ => fallback }",
        ),
        Slide(
            title="Patterns and guards",
            text="Cases can match on shape and pull values out. when adds an extra condition to a case.",
            code=r"""String describe(Object o) => switch (o) {
      int n when n < 0 => 'negative int',
      int n => 'int $n',
      String s => 'text of ${s.length}',
      (int a, int b) => 'pair summing to ${a + b}',
      _ => 'something else',
    };
void main() {
  for (final o in [-3, 7, 'hey', (2, 5), 1.5]) print(describe(o));
}""",
            output="negative int\nint 7\ntext of 3\npair summing to 7\nsomething else",
            point="Patterns match types and shapes; when adds conditions.",
        ),
        Slide(
            title="The for loop",
            text="for (start; condition; step) is the counting loop. The counter lives only inside the loop.",
            code=r"""void main() {
  for (var i = 0; i < 3; i++) {
    print('i = $i');
  }
}""",
            output="i = 0\ni = 1\ni = 2",
            point="for (var i = 0; i < n; i++) runs n times.",
        ),
        Slide(
            title="for-in",
            text="for (final x in collection) visits every item, with no index to get wrong.",
            code=r"""void main() {
  final scores = [70, 85, 92];
  var total = 0;
  for (final s in scores) {
    total += s;
  }
  print('$total ${total ~/ scores.length}');
}""",
            output="247 82",
            point="Use for-in when you only need the items.",
        ),
        Slide(
            title="Index and value",
            text="asMap() turns a list into index-to-item pairs, and .entries walks them. Patterns in the loop unpack each pair.",
            code=r"""void main() {
  final names = ['Ada', 'Linus'];
  for (final MapEntry(:key, :value) in names.asMap().entries) {
    print('$key $value');
  }
}""",
            output="0 Ada\n1 Linus",
            point="asMap().entries gives index and value together.",
        ),
        Slide(
            title="while and do-while",
            text="while checks before each round, so it can run zero times. do-while checks after, so it always runs at least once.",
            code=r"""void main() {
  var n = 1;
  while (n < 100) n *= 3;
  print(n);
  var tries = 10;
  do {
    print('try $tries');
    tries++;
  } while (tries < 3);
}""",
            output="243\ntry 10",
            point="do-while runs its body at least once.",
        ),
        Slide(
            title="break and continue",
            text="continue skips to the next round; break leaves the loop.",
            code=r"""void main() {
  final odds = <int>[];
  for (var i = 1; i <= 10; i++) {
    if (i.isEven) continue;
    if (i > 7) break;
    odds.add(i);
  }
  print(odds);
}""",
            output="[1, 3, 5, 7]",
            point="continue skips a round; break ends the loop.",
        ),
        Slide(
            title="Labelled loops",
            text="A label on the outer loop lets break leave both loops at once from the inner one.",
            code=r"""void main() {
  outer:
  for (var i = 1; i <= 3; i++) {
    for (var j = 1; j <= 3; j++) {
      if (i * j == 4) { print('$i,$j'); break outer; }
    }
  }
}""",
            output="2,2",
            point="break label; leaves nested loops.",
        ),
        Slide(
            title="Putting it together: FizzBuzz",
            text="A switch expression on a record of two remainders lists all four cases side by side.",
            code=r"""void main() => print([
      for (var i = 1; i <= 15; i++)
        switch ((i % 3, i % 5)) {
          (0, 0) => 'FizzBuzz',
          (0, _) => 'Fizz',
          (_, 0) => 'Buzz',
          _ => '$i',
        }
    ].join(' '));""",
            output="1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz",
            point="Switch on a record to handle combined conditions.",
        ),
    ),
)
