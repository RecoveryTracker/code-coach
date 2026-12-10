"""Collections (Dart): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` with `dart run main.dart` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="dart-collections",
    title="Collections",
    language="dart",
    blurb="List, Map and Set, collection if and for, spread, map/where/fold, lazy iterables, sorting, counting, "
    "unmodifiable lists and shared references.",
    slides=(
        Slide(
            title="Lists",
            text="A List holds items in order. add appends, insert puts an item at a position, and the type in angle brackets says what it may hold.",
            code=r"""void main() {
  final names = <String>['Ada', 'Linus'];
  names.add('Grace');
  names.insert(0, 'Alan');
  print(names);
  print('${names.length} ${names.first} ${names[2]}');
}""",
            output="[Alan, Ada, Linus, Grace]\n4 Alan Linus",
            point="final stops reassigning the list, not changing it.",
        ),
        Slide(
            title="Maps",
            text="A Map links keys to values. Looking up a missing key gives null, so the result type is nullable. Dart's default map keeps insertion order.",
            code=r"""void main() {
  final ages = {'Ada': 36, 'Linus': 28};
  ages['Grace'] = 45;
  ages.remove('Linus');
  print(ages);
  print('${ages['Ada']} ${ages['Bob']} ${ages['Bob'] ?? 0}');
  print(ages.containsKey('Grace'));
}""",
            output="{Ada: 36, Grace: 45}\n36 null 0\ntrue",
            point="map[key] is nullable: give it a default with ??.",
        ),
        Slide(
            title="Sets",
            text="A Set holds each value once and answers contains quickly. add returns false when the value was already there.",
            code=r"""void main() {
  final seen = Set.of([3, 1, 3, 2]);
  print(seen);
  print(seen.add(1));
  final other = {2, 3, 4};
  print('${seen.union(other)} ${seen.intersection(other)} ${seen.difference(other)}');
}""",
            output="{3, 1, 2}\nfalse\n{3, 1, 2, 4} {3, 2} {1}",
            point="Set: no duplicates, fast contains, set algebra.",
        ),
        Slide(
            title="Collection if and for",
            text="Inside a list literal, if adds an item only when a condition holds, and for adds one item per loop round. Flutter uses this to build lists of widgets.",
            code=r"""List<String> menu(bool loggedIn) => [
      'Home',
      if (loggedIn) 'Profile' else 'Sign in',
      for (var i = 1; i <= 2; i++) 'Page $i',
    ];
void main() {
  print(menu(true));
  print(menu(false));
}""",
            output="[Home, Profile, Page 1, Page 2]\n[Home, Sign in, Page 1, Page 2]",
            point="if and for inside [ ] build lists declaratively.",
        ),
        Slide(
            title="Spread",
            text="...list pours one collection's items into another. ...? does the same but skips a null list.",
            code=r"""void main() {
  final base = [1, 2];
  List<int>? extra;
  final all = [0, ...base, ...?extra, 3];
  final merged = {...{'a': 1}, ...{'b': 2, 'a': 9}};
  print('$all $merged');
}""",
            output="[0, 1, 2, 3] {a: 9, b: 2}",
            point="... copies items in; ...? tolerates null.",
        ),
        Slide(
            title="map, where, fold",
            text="map transforms each item, where keeps those that pass a test, and fold combines them into one value. They return lazy iterables; toList makes a list.",
            code=r"""void main() {
  final nums = [1, 2, 3, 4, 5, 6];
  final evenSquares = nums.where((n) => n.isEven).map((n) => n * n).toList();
  final total = nums.fold(0, (sum, n) => sum + n);
  print('$evenSquares $total');
}""",
            output="[4, 16, 36] 21",
            point="where, map, fold: then toList() to get a List.",
        ),
        Slide(
            title="Iterables are lazy",
            text="map and where do nothing until something reads the result, and they run again every time it is read. Call toList() once if you will use the result more than once.",
            code=r"""void main() {
  var calls = 0;
  final doubled = [1, 2, 3].map((n) { calls++; return n * 2; });
  print(calls);
  print(doubled.first);
  doubled.toList(); doubled.toList();
  print(calls);
}""",
            output="0\n2\n7",
            point="A lazy iterable re-runs on every read: toList() to cache.",
        ),
        Slide(
            title="Sorting",
            text="sort changes the list in place. A compare function orders it any way you like; compareTo gives the natural order.",
            code=r"""void main() {
  final words = ['pear', 'fig', 'apple'];
  words.sort();
  print(words);
  words.sort((a, b) => a.length.compareTo(b.length));
  print(words);
}""",
            output="[apple, fig, pear]\n[fig, pear, apple]",
            point="list.sort((a, b) => a.key.compareTo(b.key))",
        ),
        Slide(
            title="Counting with update",
            text="update changes an existing key's value, and ifAbsent supplies a starting value for a new key. Together they count anything.",
            code=r"""void main() {
  final counts = <String, int>{};
  for (final w in 'the cat the hat'.split(' ')) {
    counts.update(w, (n) => n + 1, ifAbsent: () => 1);
  }
  print(counts);
}""",
            output="{the: 2, cat: 1, hat: 1}",
            point="map.update(key, change, ifAbsent: start) counts.",
        ),
        Slide(
            title="Lists that cannot change",
            text="List.unmodifiable and const lists throw if anyone tries to change them. Handing out read-only lists protects your data.",
            code=r"""void main() {
  final fixed = List.unmodifiable([1, 2, 3]);
  try {
    fixed.add(4);
  } on UnsupportedError {
    print('cannot change');
  }
  print(fixed);
}""",
            output="cannot change\n[1, 2, 3]",
            point="Expose unmodifiable lists so callers cannot change your state.",
        ),
        Slide(
            title="Shared references",
            text="Assigning a list does not copy it: both names refer to one list. Use List.of or [...list] when you need an independent copy.",
            code=r"""void main() {
  final a = [1, 2];
  final b = a;
  final c = [...a];
  b.add(3);
  print('$a $b $c');
}""",
            output="[1, 2, 3] [1, 2, 3] [1, 2]",
            point="= shares; [...list] copies.",
        ),
        Slide(
            title="Useful iterable helpers",
            text="any and every test items, firstWhere finds one (with orElse for none), and take and skip slice lazily.",
            code=r"""void main() {
  final nums = [5, 12, 8, 20];
  print('${nums.any((n) => n > 15)} ${nums.every((n) => n > 1)}');
  print(nums.firstWhere((n) => n > 9, orElse: () => -1));
  print(nums.firstWhere((n) => n > 99, orElse: () => -1));
  print(nums.skip(1).take(2).toList());
}""",
            output="true true\n12\n-1\n[12, 8]",
            point="any, every, firstWhere, take and skip cover most searches.",
        ),
    ),
)
