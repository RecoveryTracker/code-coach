"""Async Dart and Errors: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` with `dart run main.dart` and requires the two to agree. Delays only ever decide an ORDER, never a printed
time."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="dart-async",
    title="Async Dart and Errors",
    language="dart",
    blurb="Exceptions and try/catch/finally, custom exceptions, Futures, async/await, the event queue, Future.wait, "
    "errors in async code, Streams, async* generators and isolates.",
    slides=(
        Slide(
            title="try, on and catch",
            text="on Type catches one kind of exception; catch (e) gives you the object. finally always runs afterwards.",
            code=r"""void main() {
  try {
    int.parse('abc');
  } on FormatException catch (e) {
    print('bad number: ${e.source}');
  } finally {
    print('done');
  }
}""",
            output="bad number: abc\ndone",
            point="on Type catch (e) handles one kind of failure.",
        ),
        Slide(
            title="Your own exceptions",
            text="Implement Exception for failures callers are expected to handle. Errors such as ArgumentError are for bugs in the calling code.",
            code=r"""class InsufficientFunds implements Exception {
  final int shortBy;
  InsufficientFunds(this.shortBy);
  @override String toString() => 'short by $shortBy';
}
int pay(int balance, int cost) => cost > balance ? throw InsufficientFunds(cost - balance) : balance - cost;
void main() {
  print(pay(100, 30));
  try { pay(20, 50); } on InsufficientFunds catch (e) { print(e); }
}""",
            output="70\nshort by 30",
            point="Exception: expected failures. Error: programmer mistakes.",
        ),
        Slide(
            title="Future: a value that comes later",
            text="A Future is a promise of a value. then runs when it arrives, so the line after the call prints first.",
            code=r"""Future<String> load() => Future.delayed(const Duration(milliseconds: 10), () => 'data');
void main() {
  load().then((v) => print('got $v'));
  print('waiting...');
}""",
            output="waiting...\ngot data",
            point="Futures complete later; code after them runs first.",
        ),
        Slide(
            title="async and await",
            text="await pauses an async function until the Future completes, then hands back its value. The code reads top to bottom like ordinary code.",
            code=r"""Future<int> fetchAge(String name) async {
  await Future.delayed(const Duration(milliseconds: 10));
  return name.length * 10;
}
Future<void> main() async {
  print('start');
  final age = await fetchAge('Ada');
  print('age $age');
}""",
            output="start\nage 30",
            point="async functions return Futures; await unwraps them.",
        ),
        Slide(
            title="The order things run",
            text="Plain code runs first. Then microtasks, such as completed Futures, and then queued events such as timers, even a zero-length one.",
            code=r"""import 'dart:async';
void main() {
  print('A');
  Timer.run(() => print('D'));
  scheduleMicrotask(() => print('C'));
  print('B');
}""",
            output="A\nB\nC\nD",
            point="Sync code, then microtasks, then events.",
        ),
        Slide(
            title="Future.wait runs in parallel",
            text="Future.wait starts several Futures together and waits for all of them. The results come back in the order you listed them, not the order they finished.",
            code=r"""Future<String> job(String name, int ms) async {
  await Future.delayed(Duration(milliseconds: ms));
  print('finished $name');
  return name;
}
Future<void> main() async {
  final results = await Future.wait([job('slow', 30), job('fast', 10)]);
  print(results);
}""",
            output="finished fast\nfinished slow\n[slow, fast]",
            point="Future.wait: parallel work, results in listed order.",
        ),
        Slide(
            title="Errors in async code",
            text="An exception thrown inside an async function fails its Future. await turns that back into a throw, so an ordinary try/catch handles it.",
            code=r"""Future<String> load() async {
  await Future.delayed(Duration.zero);
  throw StateError('offline');
}
Future<void> main() async {
  try {
    await load();
  } on StateError catch (e) { print('caught: ${e.message}'); }
}""",
            output="caught: offline",
            point="await + try/catch handles async errors.",
        ),
        Slide(
            title="Streams",
            text="A Stream delivers many values over time, where a Future delivers one. await for handles each value as it arrives.",
            code=r"""Stream<int> ticks(int n) => Stream.periodic(const Duration(milliseconds: 5), (i) => i + 1).take(n);
Future<void> main() async {
  await for (final t in ticks(3)) {
    print('tick $t');
  }
  print('stream done');
}""",
            output="tick 1\ntick 2\ntick 3\nstream done",
            point="Future: one value later. Stream: many values over time.",
        ),
        Slide(
            title="async* generators",
            text="An async* function builds a Stream, handing out values with yield. Streams also have map and where, like lists.",
            code=r"""Stream<int> countdown(int from) async* {
  for (var i = from; i > 0; i--) {
    await Future.delayed(const Duration(milliseconds: 1));
    yield i;
  }
}
Future<void> main() async {
  final evens = await countdown(6).where((n) => n.isEven).toList();
  print(evens);
}""",
            output="[6, 4, 2]",
            point="async* + yield produce a Stream.",
        ),
        Slide(
            title="Timeouts",
            text="timeout fails a Future that takes too long, and onTimeout can supply a fallback value instead.",
            code=r"""Future<String> slow() => Future.delayed(const Duration(seconds: 5), () => 'late');
Future<void> main() async {
  final v = await slow().timeout(
    const Duration(milliseconds: 20),
    onTimeout: () => 'fallback',
  );
  print(v);
}""",
            output="fallback",
            point="Never wait forever on the network: add a timeout.",
        ),
        Slide(
            title="Forgetting await",
            text="Without await, an async call starts but nothing waits for it, so its output arrives after code you expected it to come before.",
            code=r"""Future<void> save() async {
  await Future.delayed(const Duration(milliseconds: 5));
  print('saved');
}
Future<void> main() async {
  save();                 // forgot await
  print('closing app');
  await Future.delayed(const Duration(milliseconds: 20));
}""",
            output="closing app\nsaved",
            point="Turn on the unawaited_futures lint to catch missing awaits.",
        ),
        Slide(
            title="Isolates for heavy work",
            text="Dart runs your code on one thread, so long calculations freeze a Flutter UI. Isolate.run moves the work to another isolate and returns its result as a Future.",
            code=r"""import 'dart:isolate';
int sumTo(int n) { var s = 0; for (var i = 1; i <= n; i++) s += i; return s; }
Future<void> main() async {
  final total = await Isolate.run(() => sumTo(1000000));
  print(total);
}""",
            output="500000500000",
            point="Isolate.run keeps heavy work off the UI thread.",
        ),
    ),
)
