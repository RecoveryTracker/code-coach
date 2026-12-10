"""Decisions and Loops (Ruby): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with `ruby main.rb` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="ruby-control",
    title="Decisions and Loops",
    language="ruby",
    blurb="if/elsif/else, unless, modifiers, if as a value, case/when with ranges and classes, each, times, upto and "
    "step, while and until, next and break, and FizzBuzz.",
    slides=(
        Slide(
            title="if / elsif / else",
            text="Ruby spells it elsif, and every if block ends with end. No brackets are needed around the condition.",
            code=r"""temp = 25
if temp > 30
  puts "hot"
elsif temp > 20
  puts "warm"
else
  puts "cold"
end""",
            output="warm",
            point="if ... elsif ... else ... end",
        ),
        Slide(
            title="unless and modifiers",
            text="unless means 'if not'. A short if or unless can go after the statement it guards, which reads like English.",
            code=r"""logged_in = false
puts "please sign in" unless logged_in
items = 3
puts "you have items" if items > 0
puts "never shown" if items > 10""",
            output="please sign in\nyou have items",
            point="statement if condition: a one-line guard.",
        ),
        Slide(
            title="if returns a value",
            text="In Ruby, if is an expression: it produces the value of whichever branch ran. The ternary does the same in one line.",
            code=r'''n = 7
kind = if n.even? then "even" else "odd" end
size = n > 5 ? "big" : "small"
puts "#{n} is #{kind} and #{size}"''',
            output="7 is odd and big",
            point="Everything in Ruby returns a value, if included.",
        ),
        Slide(
            title="case / when",
            text="case compares a value against each when in turn, using ===. A when can match a range, a list of values or a class. Watch out: 1.5 counts as small, because 1..9 covers the decimals in between too.",
            code=r"""def describe(x)
  case x
  when 0 then "zero"
  when 1..9 then "small"
  when Integer then "big number"
  when String, Symbol then "text"
  else "something else"
  end
end
puts [0, 5, 42, "hi", 1.5, nil].map { |x| describe(x) }.join(", ")""",
            output="zero, small, big number, text, small, something else",
            point="case/when matches values, ranges and classes.",
        ),
        Slide(
            title="each",
            text="Ruby rarely uses a counting for loop. Collections have each, which runs a block once per item. The item arrives in |pipes|.",
            code=r"""scores = [70, 85, 92]
total = 0
scores.each do |s|
  total += s
end
puts total, total / scores.size""",
            output="247\n82",
            point="collection.each { |item| ... } is Ruby's main loop.",
        ),
        Slide(
            title="Counting loops",
            text="Integers can loop for you: times counts from 0, upto and downto walk a range, and step moves by more than one.",
            code=r"""3.times { |i| print i }
puts
1.upto(3) { |i| print i }
puts
3.downto(1) { |i| print i }
puts
p 0.step(10, 5).to_a""",
            output="012\n123\n321\n[0, 5, 10]",
            point="n.times, a.upto(b) and step replace for loops.",
        ),
        Slide(
            title="each_with_index",
            text="When you need the position as well as the item, each_with_index passes both.",
            code=r"""%w[Ada Linus].each_with_index do |name, i|
  puts "#{i}: #{name}"
end""",
            output="0: Ada\n1: Linus",
            point="%w[a b] makes an array of words; each_with_index adds positions.",
        ),
        Slide(
            title="while and until",
            text="while repeats while a condition is true; until repeats until it becomes true.",
            code=r'''n = 1
n *= 3 while n < 100
puts n
countdown = 3
until countdown.zero?
  print countdown, " "
  countdown -= 1
end
puts "liftoff"''',
            output="243\n3 2 1 liftoff",
            point="until x is the same as while !x.",
        ),
        Slide(
            title="next and break",
            text="next skips to the next round of a loop or block; break leaves it entirely.",
            code=r"""odds = []
(1..10).each do |i|
  next if i.even?
  break if i > 7
  odds << i
end
p odds""",
            output="[1, 3, 5, 7]",
            point="next skips a round; break stops the loop.",
        ),
        Slide(
            title="loop and break with a value",
            text="loop repeats forever until a break. break can hand a value back as the result of the whole loop.",
            code=r"""n = 0
found = loop do
  n += 7
  break n if n % 5 == 0
end
puts found""",
            output="35",
            point="break value returns a value from a loop.",
        ),
        Slide(
            title="Ranges",
            text="1..5 includes 5; 1...5 stops before it. Ranges have their own methods and work for letters too.",
            code=r"""p (1..5).to_a
p (1...5).to_a
p ("a".."e").step(2).to_a
puts (1..100).sum, (1..10).include?(10)""",
            output='[1, 2, 3, 4, 5]\n[1, 2, 3, 4]\n["a", "c", "e"]\n5050\ntrue',
            point="a..b includes b; a...b does not.",
        ),
        Slide(
            title="Putting it together: FizzBuzz",
            text="case with no value tests each when as a condition. map collects the answers.",
            code=r"""words = (1..15).map do |i|
  case
  when i % 15 == 0 then "FizzBuzz"
  when i % 3 == 0 then "Fizz"
  when i % 5 == 0 then "Buzz"
  else i.to_s
  end
end
puts words.join(" ")""",
            output="1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz",
            point="A bare case is a tidy if/elsif chain.",
        ),
    ),
)
