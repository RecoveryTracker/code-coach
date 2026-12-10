"""Methods and Blocks (Ruby): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with `ruby main.rb` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="ruby-methods",
    title="Methods and Blocks",
    language="ruby",
    blurb="def and implicit return, default and keyword arguments, splats, predicate names, blocks, yield, "
    "block_given?, procs and lambdas, &:symbol, closures and method objects.",
    slides=(
        Slide(
            title="Defining methods",
            text="def defines a method. The last expression is returned automatically, so return is only needed to leave early. Brackets on calls are optional.",
            code=r"""def square(n)
  n * n
end
def sign(n)
  return "zero" if n.zero?
  n.positive? ? "plus" : "minus"
end
puts square(5), sign(0), sign(-3)""",
            output="25\nzero\nminus",
            point="Ruby returns the last expression; use return to exit early.",
        ),
        Slide(
            title="Default and keyword arguments",
            text="Parameters can have defaults. Keyword arguments, name:, are passed by name in any order, and a keyword without a default is required.",
            code=r'''def greet(name, greeting: "Hello", punctuation: "!")
  "#{greeting}, #{name}#{punctuation}"
end
puts greet("Ada")
puts greet("Linus", punctuation: "?", greeting: "Hi")''',
            output="Hello, Ada!\nHi, Linus?",
            point="Keyword arguments make calls self-describing.",
        ),
        Slide(
            title="Collecting arguments",
            text="*args gathers extra positional arguments into an array, and **opts gathers extra keyword arguments into a hash. A * when calling spreads an array back out.",
            code=r"""def total(*nums) = nums.sum
def keys_of(**opts) = opts.keys
puts total(1, 2, 3)
p keys_of(color: "red", size: 2)
args = [4, 5]
puts total(*args)""",
            output="6\n[:color, :size]\n9",
            point="*args for many positional, **opts for many keyword arguments.",
        ),
        Slide(
            title="Naming conventions",
            text="Methods ending in ? answer yes or no. Methods ending in ! modify the object or are the 'dangerous' version. Ruby relies on these names, not on keywords.",
            code=r"""def adult?(age) = age >= 18
list = [3, 1, 2]
puts adult?(20)
p list.sort, list
list.sort!
p list""",
            output="true\n[1, 2, 3]\n[3, 1, 2]\n[1, 2, 3]",
            point="? for questions, ! for methods that change things.",
        ),
        Slide(
            title="Blocks",
            text="A block is a chunk of code passed to a method, written with do...end or braces. Methods like each and map call it for each item.",
            code=r"""[1, 2, 3].each { |n| puts n * 10 }
doubled = [1, 2, 3].map do |n|
  n * 2
end
p doubled""",
            output="10\n20\n30\n[2, 4, 6]",
            point="Braces for one-line blocks, do...end for longer ones.",
        ),
        Slide(
            title="yield",
            text="A method calls the block it was given with yield. Whatever is passed to yield becomes the block's parameters, and the block's value comes back.",
            code=r"""def twice
  yield 1
  yield 2
end
twice { |n| puts "called with #{n}" }
def transform(x) = yield(x)
puts transform(5) { |v| v * 100 }""",
            output="called with 1\ncalled with 2\n500",
            point="yield runs the caller's block.",
        ),
        Slide(
            title="block_given?",
            text="block_given? asks whether the caller passed a block, so a method can offer a default behaviour when none was given.",
            code=r"""def label(name)
  block_given? ? yield(name) : name.capitalize
end
puts label("ada")
puts label("ada") { |n| n.upcase + "!" }""",
            output="Ada\nADA!",
            point="Check block_given? before yielding.",
        ),
        Slide(
            title="Wrapping work in a block",
            text="Blocks are perfect for 'do some set-up, run the caller's code, then always clean up', which is how File.open closes files for you.",
            code=r"""def timed(label)
  puts "start #{label}"
  result = yield
  puts "end #{label}"
  result
ensure
  puts "cleanup #{label}"
end
puts timed("job") { 6 * 7 }""",
            output="start job\nend job\ncleanup job\n42",
            point="Methods that take blocks can guarantee clean-up.",
        ),
        Slide(
            title="Procs and lambdas",
            text="A lambda is a block stored in a variable. Call it with .call or .(). Lambdas check their argument count; plain procs do not.",
            code=r"""square = ->(x) { x * x }
puts square.call(4), square.(5)
loose = proc { |a, b| "#{a.inspect} #{b.inspect}" }
puts loose.call(1)
begin
  square.call(1, 2)
rescue ArgumentError => e
  puts e.class
end""",
            output="16\n25\n1 nil\nArgumentError",
            point="->(x) { } is a lambda: a function value with strict arguments.",
        ),
        Slide(
            title="&:symbol shorthand",
            text="&:upcase turns a method name into a block that calls that method on each item. It shortens the most common kind of block.",
            code=r"""words = %w[apple fig]
p words.map(&:upcase)
p words.map(&:length)
p [1, 2, 3, 4].select(&:even?)""",
            output='["APPLE", "FIG"]\n[5, 3]\n[2, 4]',
            point="map(&:method) calls that method on every item.",
        ),
        Slide(
            title="Closures",
            text="Blocks and lambdas remember the variables around them, and can change them. Each counter made here keeps its own count.",
            code=r"""def make_counter
  count = 0
  -> { count += 1 }
end
a = make_counter
b = make_counter
puts a.call, a.call, b.call""",
            output="1\n2\n1",
            point="A lambda carries the variables it was made with.",
        ),
        Slide(
            title="Methods as objects",
            text="method(:name) gives a method as an object you can pass around like a lambda, including with & to use it as a block.",
            code=r"""def shout(s) = s.upcase + "!"
m = method(:shout)
puts m.call("hi")
p %w[a b].map(&m)
p m.arity""",
            output='HI!\n["A!", "B!"]\n1',
            point="method(:name) turns a method into a passable object.",
        ),
    ),
)
