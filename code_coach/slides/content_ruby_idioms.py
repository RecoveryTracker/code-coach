"""Errors and Idiomatic Ruby: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with `ruby main.rb` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="ruby-idioms",
    title="Errors and Idiomatic Ruby",
    language="ruby",
    blurb="begin/rescue/ensure, custom errors, retry, &. safe navigation, ||= memoising, frozen strings, pattern "
    "matching with case/in, dig, each_with_object, metaprogramming and custom enumerators.",
    slides=(
        Slide(
            title="rescue and ensure",
            text="Code that might fail goes in begin. rescue handles a named kind of error, and ensure always runs afterwards. Inside a method, the begin can be left out.",
            code=r"""def parse(text)
  Integer(text)
rescue ArgumentError => e
  puts "bad input: #{e.message}"
  0
ensure
  puts "parsed #{text.inspect}"
end
p parse("42"), parse("abc")""",
            output='parsed "42"\nbad input: invalid value for Integer(): "abc"\nparsed "abc"\n42\n0',
            point="rescue the specific error you can handle; ensure cleans up.",
        ),
        Slide(
            title="Raising your own errors",
            text="raise stops a method that cannot do its job. Subclass StandardError for your own error types, and add fields the rescuer can use.",
            code=r"""class InsufficientFunds < StandardError
  attr_reader :short_by
  def initialize(short_by) = (@short_by = short_by; super("short by #{short_by}"))
end
def pay(balance, cost) = cost > balance ? raise(InsufficientFunds, cost - balance) : balance - cost
begin
  pay(20, 50)
rescue InsufficientFunds => e
  puts e.message, e.short_by
end""",
            output="short by 30\n30",
            point="Inherit from StandardError, not Exception.",
        ),
        Slide(
            title="retry",
            text="retry inside rescue runs the begin block again. Always cap the number of attempts so a permanent failure cannot loop forever.",
            code=r"""attempts = 0
begin
  attempts += 1
  raise "flaky network" if attempts < 3
  puts "succeeded on attempt #{attempts}"
rescue RuntimeError
  retry if attempts < 5
  puts "gave up"
end""",
            output="succeeded on attempt 3",
            point="retry with a limit for transient failures.",
        ),
        Slide(
            title="Safe navigation: &.",
            text="a&.b calls b only if a is not nil, and gives nil otherwise. It replaces chains of nil checks.",
            code=r'''User = Struct.new(:name, :address)
Address = Struct.new(:city)
with = User.new("Ada", Address.new("Leeds"))
without = User.new("Bob", nil)
puts with.address&.city
p without.address&.city
puts without.address&.city || "unknown"''',
            output="Leeds\nnil\nunknown",
            point="&. turns a nil crash into a nil value.",
        ),
        Slide(
            title="Memoising with ||=",
            text="x ||= value assigns only when x is nil or false. In a method it caches an expensive result, so the work runs once.",
            code=r"""class Report
  def data
    @data ||= begin
      puts "computing..."
      [1, 2, 3].sum
    end
  end
end
r = Report.new
puts r.data, r.data""",
            output="computing...\n6\n6",
            point="@x ||= ... computes once and remembers.",
        ),
        Slide(
            title="Frozen string literals",
            text="The magic comment at the top makes every string literal in the file frozen. That saves memory and catches accidental changes to shared text.",
            code=r"""# frozen_string_literal: true
greeting = "hello"
puts greeting.frozen?
begin
  greeting << " world"
rescue FrozenError
  puts "cannot modify a frozen string"
end
puts (+greeting << " world")""",
            output="true\ncannot modify a frozen string\nhello world",
            point="Freeze literals; use +\"str\" or dup for a mutable copy.",
        ),
        Slide(
            title="Pattern matching",
            text="case/in matches the shape of data, not just its value, and pulls out the parts it names. It is ideal for parsed JSON.",
            code=r"""def describe(event)
  case event
  in { type: "click", x: Integer => x, y: Integer => y } then "click at #{x},#{y}"
  in { type: "key", key: String => k } if k.length == 1 then "key #{k}"
  in { type: String => t } then "unknown #{t}"
  end
end
puts describe({ type: "click", x: 3, y: 4 })
puts describe({ type: "key", key: "a" })
puts describe({ type: "scroll" })""",
            output="click at 3,4\nkey a\nunknown scroll",
            point="case/in matches structure and binds the pieces.",
        ),
        Slide(
            title="Deconstructing with =>",
            text="value => pattern unpacks a hash or array into variables in one line, and raises if the shape does not match.",
            code=r"""config = { db: { host: "localhost", port: 5432 } }
config => { db: { host:, port: } }
puts "#{host}:#{port}"
point = [3, 4]
point => [x, y]
puts x + y""",
            output="localhost:5432\n7",
            point="data => pattern: unpack, or fail loudly.",
        ),
        Slide(
            title="dig into nested data",
            text="dig follows a path of keys and indexes, and returns nil as soon as one is missing instead of crashing.",
            code=r"""data = { users: [{ name: "Ada", tags: ["admin"] }] }
p data.dig(:users, 0, :name)
p data.dig(:users, 0, :tags, 0)
p data.dig(:users, 5, :name)""",
            output='"Ada"\n"admin"\nnil',
            point="dig reads nested data safely.",
        ),
        Slide(
            title="each_with_object",
            text="each_with_object builds up a result object, such as a hash, while walking a collection, without the return-the-accumulator dance of reduce.",
            code=r"""words = %w[apple avocado banana]
index = words.each_with_object(Hash.new { |h, k| h[k] = [] }) do |w, acc|
  acc[w[0]] << w
end
index.each { |letter, ws| puts "#{letter}: #{ws.join(', ')}" }""",
            output="a: apple, avocado\nb: banana",
            point="each_with_object(start) { |item, acc| ... } builds results.",
        ),
        Slide(
            title="A peek at metaprogramming",
            text="Ruby code can write methods at run time. define_method creates one per name in a loop; it powers libraries like Rails. Use it sparingly: it is hard to read.",
            code=r"""class Light
  STATES = %i[off dim bright]
  attr_reader :state
  STATES.each do |s|
    define_method(:"#{s}!") { @state = s }
    define_method(:"#{s}?") { @state == s }
  end
end
l = Light.new; l.dim!
puts l.dim?, l.bright?, l.state""",
            output="true\nfalse\ndim",
            point="define_method writes methods from data: powerful, use rarely.",
        ),
        Slide(
            title="Custom enumerators",
            text="Enumerator.new turns any generating loop into a collection you can take from, even an endless one. Add lazy to filter it without running forever.",
            code=r"""fib = Enumerator.new do |out|
  a, b = 0, 1
  loop { out << a; a, b = b, a + b }
end
p fib.take(10)
p fib.lazy.select(&:even?).first(4)""",
            output="[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n[0, 2, 8, 34]",
            point="Enumerator.new makes any sequence behave like a collection.",
        ),
    ),
)
