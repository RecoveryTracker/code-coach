"""Classes and Modules (Ruby): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` with `ruby main.rb` and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="ruby-classes",
    title="Classes and Modules",
    language="ruby",
    blurb="Classes and initialize, attr_reader and friends, to_s, class methods, inheritance and super, private, "
    "modules as mixins, Comparable, Enumerable, Data and Struct, duck typing and ==.",
    slides=(
        Slide(
            title="A class",
            text="initialize runs when you call new. Instance variables start with @ and belong to that one object.",
            code=r"""class Dog
  def initialize(name)
    @name = name
  end
  def speak = "#{@name} says woof"
end
puts Dog.new("Rex").speak""",
            output="Rex says woof",
            point="@variables hold each object's own data.",
        ),
        Slide(
            title="attr_reader and attr_accessor",
            text="Instance variables are private. attr_reader writes a getter for you, attr_writer a setter, and attr_accessor both.",
            code=r"""class User
  attr_reader :name
  attr_accessor :age
  def initialize(name, age) = (@name, @age = name, age)
end
u = User.new("Ada", 36)
u.age += 1
puts "#{u.name} #{u.age}"
puts u.respond_to?(:name=)""",
            output="Ada 37\nfalse",
            point="attr_reader for read-only, attr_accessor for read-write.",
        ),
        Slide(
            title="to_s and inspect",
            text="puts calls to_s, and p calls inspect. Defining them makes your objects print usefully.",
            code=r"""class Point
  def initialize(x, y) = (@x, @y = x, y)
  def to_s = "(#{@x}, #{@y})"
  def inspect = "#<Point #{@x},#{@y}>"
end
pt = Point.new(1, 2)
puts pt
p pt""",
            output="(1, 2)\n#<Point 1,2>",
            point="Define to_s for people and inspect for debugging.",
        ),
        Slide(
            title="Class methods",
            text="def self.name defines a method on the class itself, called as ClassName.name. A common use is an alternative constructor.",
            code=r"""class Temp
  attr_reader :celsius
  def initialize(celsius) = @celsius = celsius
  def self.from_f(f) = new((f - 32) * 5 / 9.0)
end
puts Temp.from_f(212).celsius""",
            output="100.0",
            point="self.method belongs to the class, not to its objects.",
        ),
        Slide(
            title="Inheritance and super",
            text="class Cat < Animal inherits Animal's methods. super calls the parent's version of the current method, so a child can extend it rather than replace it.",
            code=r"""class Animal
  def initialize(name) = @name = name
  def speak = "#{@name} makes a sound"
end
class Cat < Animal
  def speak = super + ": meow"
end
puts Cat.new("Tom").speak
p Cat.ancestors.first(3)""",
            output="Tom makes a sound: meow\n[Cat, Animal, Object]",
            point="super reuses the parent's method.",
        ),
        Slide(
            title="private methods",
            text="Methods listed after private can only be called from inside the object. They are helpers, not part of the public interface.",
            code=r"""class Account
  def initialize = @balance = 0
  def deposit(n) = (validate!(n); @balance += n)
  def balance = @balance
  private
  def validate!(n) = (raise ArgumentError, "positive only" unless n.positive?)
end
a = Account.new
a.deposit(50)
puts a.balance, a.respond_to?(:validate!)""",
            output="50\nfalse",
            point="Keep helpers private; expose only what callers need.",
        ),
        Slide(
            title="Modules as mixins",
            text="A module bundles methods that any class can include. It shares behaviour without inheritance, and a class can include many modules.",
            code=r"""module Greets
  def greet = "Hi, I am #{name}"
end
class Person
  include Greets
  attr_reader :name
  def initialize(name) = @name = name
end
puts Person.new("Ada").greet
puts Person.include?(Greets)""",
            output="Hi, I am Ada\ntrue",
            point="include Module mixes its methods into a class.",
        ),
        Slide(
            title="Comparable",
            text="Define <=> and include Comparable, and you get <, >, ==, between?, clamp and sorting for free.",
            code=r"""class Version
  include Comparable
  attr_reader :parts
  def initialize(s) = @parts = s.split(".").map(&:to_i)
  def <=>(other) = parts <=> other.parts
  def to_s = parts.join(".")
end
v = %w[1.10 1.2 1.9].map { |s| Version.new(s) }
puts v.sort.join(" "), Version.new("1.10") > Version.new("1.9")""",
            output="1.2 1.9 1.10\ntrue",
            point="<=> plus Comparable gives every comparison.",
        ),
        Slide(
            title="Enumerable",
            text="Define each and include Enumerable, and your class gains map, select, sort, sum, first and dozens more.",
            code=r"""class Playlist
  include Enumerable
  def initialize(*songs) = @songs = songs
  def each(&block) = @songs.each(&block)
end
list = Playlist.new("b-side", "anthem", "coda")
p list.sort
p list.map(&:length).sum, list.include?("coda")""",
            output='["anthem", "b-side", "coda"]\n16\ntrue',
            point="each + Enumerable = the whole collection toolbox.",
        ),
        Slide(
            title="Data for value objects",
            text="Data.define makes a small immutable class with a constructor, readers, equality and a readable inspect. with returns a changed copy.",
            code=r"""Point = Data.define(:x, :y) do
  def +(o) = with(x: x + o.x, y: y + o.y)
end
a = Point.new(x: 1, y: 2)
b = Point.new(1, 2)
puts a == b
c = a + b
puts c.x, c.y, c.frozen?""",
            output="true\n2\n4\ntrue",
            point="Data.define for immutable value objects.",
        ),
        Slide(
            title="Duck typing",
            text="Ruby cares what an object can do, not what class it is. Anything with the right method works, and respond_to? asks before calling.",
            code=r"""class Duck
  def speak = "Quack"
end
class Robot; def speak = "Beep"; end
[Duck.new, Robot.new, 42].each do |thing|
  puts thing.respond_to?(:speak) ? thing.speak : "#{thing.inspect} cannot speak"
end""",
            output="Quack\nBeep\n42 cannot speak",
            point="If it responds to the method, it works.",
        ),
        Slide(
            title="== versus equal?",
            text="== asks whether two values are equivalent and classes can redefine it. equal? asks whether they are the very same object.",
            code=r"""a = "hi"
b = "hi"
puts a == b, a.equal?(b), a.equal?(a)
puts 1 == 1.0, 1.eql?(1.0)""",
            output="true\nfalse\ntrue\ntrue\nfalse",
            point="== for value, equal? for identity.",
        ),
    ),
)
