"""Ruby Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code` with
`ruby main.rb` and requires the two to agree. Slides avoid printing Hashes with p/inspect, whose format changed in
Ruby 3.4."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="ruby-basics",
    title="Ruby Basics",
    language="ruby",
    blurb="puts, p and print, variables, interpolation, everything is an object, integer and float maths, strings, "
    "symbols, nil and truthiness, conversions and constants.",
    slides=(
        Slide(
            title="Your first program",
            text="puts prints a value followed by a new line. Ruby needs no main function and no semicolons: the file runs from top to bottom.",
            code='puts "Hello, Ruby!"',
            output="Hello, Ruby!",
            point="puts prints a line.",
        ),
        Slide(
            title="puts, print and p",
            text="puts adds a newline, print does not, and p shows a value the way you would write it in code, quotes included. p is the debugging favourite.",
            code=r"""print "a"
print "b\n"
puts "text"
p "text"
p [1, "two", nil]""",
            output='ab\ntext\n"text"\n[1, "two", nil]',
            point="Use p to see exactly what a value is.",
        ),
        Slide(
            title="Variables and interpolation",
            text="Variables need no declaration or type. Inside double quotes, #{ } inserts any expression; single quotes keep the text exactly as written.",
            code=r"""name = "Ada"
age = 36
puts "#{name} is #{age + 1} next year"
puts 'single quotes: #{name}'""",
            output="Ada is 37 next year\nsingle quotes: #{name}",
            point="\"#{expr}\" interpolates; single quotes do not.",
        ),
        Slide(
            title="Everything is an object",
            text="Numbers, strings and even nil are objects with methods. You can ask any value its class, or call methods directly on a literal.",
            code=r"""puts 5.class
puts 5.even?
puts -3.abs
puts "hi".upcase
puts nil.to_a.inspect""",
            output="Integer\nfalse\n3\nHI\n[]",
            point="Every value is an object: call methods on anything.",
        ),
        Slide(
            title="Integer and float maths",
            text="Dividing two integers gives an integer, rounded down. Use a float, or fdiv, to keep the fraction. ** is power, and integers grow as big as needed.",
            code=r"""puts 7 / 2
puts 7 % 2
puts 7 / 2.0
puts 7.fdiv(2)
puts 2 ** 100""",
            output="3\n1\n3.5\n3.5\n1267650600228229401496703205376",
            point="Integer / Integer rounds down; Ruby integers never overflow.",
        ),
        Slide(
            title="Strings",
            text="Strings have a large toolbox. Methods ending in ? return true or false. Indexes count from 0, and negative ones count from the end.",
            code=r"""s = "Hello, world"
puts s.length
puts s[0, 5]
puts s[-5..]
puts s.include?("world")
puts s.sub("world", "Ruby")""",
            output="12\nHello\nworld\ntrue\nHello, Ruby",
            point="Methods ending in ? answer yes-or-no questions.",
        ),
        Slide(
            title="Bang methods change in place",
            text="Many methods come in pairs: upcase returns a new string, while upcase! changes the string itself. The ! warns you that something is modified.",
            code=r"""s = "ruby"
t = s.upcase
puts s, t
s.upcase!
puts s""",
            output="ruby\nRUBY\nRUBY",
            point="method! modifies the object; method returns a copy.",
        ),
        Slide(
            title="Symbols",
            text="A symbol, :name, is a fixed, reusable label. Every :name is the very same object, which makes symbols ideal as hash keys and option names.",
            code=r"""puts :status.class
puts :status.to_s + "!"
puts :status.equal?(:status)
puts "status".equal?("status")""",
            output="Symbol\nstatus!\ntrue\nfalse",
            point="Symbols are labels: use them for keys and options.",
        ),
        Slide(
            title="nil and truthiness",
            text="Only nil and false count as false. Unlike many languages, 0 and the empty string are true.",
            code=r"""[nil, false, 0, "", []].each do |v|
  puts "#{v.inspect} is #{v ? 'truthy' : 'falsy'}"
end""",
            output='nil is falsy\nfalse is falsy\n0 is truthy\n"" is truthy\n[] is truthy',
            point="Only nil and false are falsy in Ruby.",
        ),
        Slide(
            title="Conversions",
            text="to_i, to_f and to_s convert leniently: \"42abc\".to_i is 42 and \"abc\".to_i is 0. Integer(...) is strict and raises on bad input.",
            code=r"""puts "42abc".to_i
puts "abc".to_i
puts "3.5".to_f + 1
puts 7.to_s + "!"
puts Integer("12") + 1""",
            output="42\n0\n4.5\n7!\n13",
            point="to_i is forgiving; Integer() is strict.",
        ),
        Slide(
            title="Constants",
            text="A name starting with a capital letter is a constant. Ruby only warns if you reassign one, and freeze stops the object itself being changed.",
            code=r"""MAX_TRIES = 3
COLORS = ["red", "green"].freeze
puts MAX_TRIES * 2
puts COLORS.frozen?
begin
  COLORS << "blue"
rescue FrozenError
  puts "cannot add to a frozen array"
end""",
            output="6\ntrue\ncannot add to a frozen array",
            point="Capitalised names are constants; freeze makes values read-only.",
        ),
        Slide(
            title="Comparisons",
            text="== compares values. The spaceship operator <=> returns -1, 0 or 1, and between? checks a range.",
            code=r"""puts 1 == 1.0
puts "a" == "a"
puts (1 <=> 2), ("b" <=> "a")
puts 5.between?(1, 10)""",
            output="true\ntrue\n-1\n1\ntrue",
            point="<=> returns -1, 0 or 1: the basis of all sorting.",
        ),
    ),
)
