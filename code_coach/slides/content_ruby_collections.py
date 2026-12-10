"""Arrays, Hashes and Enumerable (Ruby): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with `ruby main.rb` and requires the two to agree. Hashes are printed through
explicit formatting, never p, because Hash#inspect changed in Ruby 3.4."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="ruby-collections",
    title="Arrays, Hashes and Enumerable",
    language="ruby",
    blurb="Arrays and their indexes, adding and removing, hashes with symbol keys, fetch and defaults, iterating hashes, "
    "map/select/reduce, sort_by, group_by and tally, each_slice and lazy.",
    slides=(
        Slide(
            title="Arrays",
            text="Arrays hold any mix of values in order. Negative indexes count from the end, and first and last read naturally.",
            code=r"""a = [10, 20, 30, 40]
p a[0], a[-1], a.first, a.last(2)
p a[1..2], a[10]
p a.length, a.include?(30)""",
            output="10\n40\n10\n[30, 40]\n[20, 30]\nnil\n4\ntrue",
            point="a[-1] is the last item; a missing index gives nil.",
        ),
        Slide(
            title="Adding and removing",
            text="<< and push add to the end, unshift to the front. pop and shift remove from each end and return what they removed.",
            code=r"""a = [2, 3]
a << 4
a.unshift(1)
p a
p a.pop, a.shift, a
a.delete(3)
p a""",
            output="[1, 2, 3, 4]\n4\n1\n[2, 3]\n[2]",
            point="<< appends; pop and shift remove from the ends.",
        ),
        Slide(
            title="Hashes",
            text="A hash maps keys to values. With symbol keys you can write name: value. A missing key gives nil.",
            code=r"""user = { name: "Ada", age: 36 }
user[:city] = "London"
puts user[:name], user[:age] + 1
p user[:email]
p user.keys, user.size""",
            output="Ada\n37\nnil\n[:name, :age, :city]\n3",
            point="{ key: value } builds a hash with symbol keys.",
        ),
        Slide(
            title="fetch and defaults",
            text="fetch raises an error for a missing key, which catches typos early, or returns the default you give it. Hash.new(0) makes every missing key read as 0.",
            code=r"""prices = { pen: 2, ink: 6 }
puts prices.fetch(:pen)
puts prices.fetch(:cap, 0)
begin
  prices.fetch(:cpa)
rescue KeyError => e
  puts e.class
end""",
            output="2\n0\nKeyError",
            point="fetch(key) fails loudly; fetch(key, default) falls back.",
        ),
        Slide(
            title="Iterating a hash",
            text="each on a hash gives a key and a value per round. Hashes remember the order keys were added.",
            code=r"""stock = { pen: 3, ink: 0, cap: 7 }
stock.each { |item, count| puts "#{item}: #{count}" }
in_stock = stock.select { |_, count| count > 0 }
p in_stock.keys""",
            output="pen: 3\nink: 0\ncap: 7\n[:pen, :cap]",
            point="hash.each { |key, value| ... } walks the pairs in order.",
        ),
        Slide(
            title="map, select, reduce",
            text="map transforms, select keeps what passes, reject drops it, and sum or reduce combines. They come from Enumerable, so arrays, hashes and ranges all have them.",
            code=r"""nums = (1..6).to_a
p nums.select(&:even?).map { |n| n * n }
p nums.reject(&:even?)
p nums.sum, nums.reduce(1) { |product, n| product * n }""",
            output="[4, 16, 36]\n[1, 3, 5]\n21\n720",
            point="Chain select, map and reduce instead of writing loops.",
        ),
        Slide(
            title="find, any?, all?, count",
            text="find returns the first match (or nil). any?, all? and none? answer yes-or-no questions about the whole collection.",
            code=r"""nums = [5, 12, 8, 20]
p nums.find { |n| n > 9 }
p nums.find { |n| n > 99 }
p nums.any? { |n| n > 15 }, nums.all?(&:positive?)
p nums.count(&:even?)""",
            output="12\nnil\ntrue\ntrue\n3",
            point="find for one, select for all, any?/all? for yes-or-no.",
        ),
        Slide(
            title="Sorting",
            text="sort uses the natural order. sort_by sorts by a key you compute, and min_by and max_by find the extremes the same way.",
            code=r"""words = %w[pear fig apple]
p words.sort
p words.sort_by(&:length)
p words.max_by(&:length)
p words.sort_by { |w| [-w.length, w] }""",
            output='["apple", "fig", "pear"]\n["fig", "pear", "apple"]\n"apple"\n["apple", "pear", "fig"]',
            point="sort_by { key } sorts by anything; arrays sort by several keys.",
        ),
        Slide(
            title="tally and group_by",
            text="tally counts how often each value appears. group_by sorts items into buckets by a key.",
            code=r"""words = %w[the cat the hat]
words.tally.each { |w, n| puts "#{w}=#{n}" }
groups = %w[apple avocado banana].group_by { |w| w[0] }
groups.each { |letter, ws| puts "#{letter}: #{ws.join(', ')}" }""",
            output="the=2\ncat=1\nhat=1\na: apple, avocado\nb: banana",
            point="tally counts; group_by buckets.",
        ),
        Slide(
            title="each_slice and each_cons",
            text="each_slice(n) cuts a collection into groups of n. each_cons(n) gives every run of n neighbours, handy for comparing each item with the next.",
            code=r"""p (1..7).each_slice(3).to_a
p [1, 4, 9, 16].each_cons(2).map { |a, b| b - a }""",
            output="[[1, 2, 3], [4, 5, 6], [7]]\n[3, 5, 7]",
            point="each_slice for batches, each_cons for neighbours.",
        ),
        Slide(
            title="zip and to_h",
            text="zip pairs up two arrays item by item. to_h turns a list of pairs into a hash.",
            code=r"""names = %w[Ada Linus]
ages = [36, 28]
pairs = names.zip(ages)
p pairs
ages_by_name = pairs.to_h
puts ages_by_name["Linus"]""",
            output='[["Ada", 36], ["Linus", 28]]\n28',
            point="zip pairs lists; to_h turns pairs into a hash.",
        ),
        Slide(
            title="Lazy for endless sequences",
            text="lazy makes map and select work one item at a time, only as needed. With it you can describe an endless sequence and take just the first few.",
            code=r"""squares = (1..).lazy.map { |n| n * n }.select(&:even?)
p squares.first(4)""",
            output="[4, 16, 36, 64]",
            point="(1..) is endless; .lazy processes only what you take.",
        ),
    ),
)
