"""Arrays (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="js-arrays",
    title="Arrays",
    language="javascript",
    blurb="Indexes, push and pop, shift, searching, slice and splice, join and split, spread, references and sorting.",
    slides=(
        Slide(
            title="Indexes start at 0",
            text="An array keeps values in order. The first is at index 0, so the last is at length - 1. Reading past the end gives undefined, not an error.",
            code=r"""const nums = [10, 20, 30];
console.log(nums[0], nums.length);
console.log(nums[nums.length - 1], nums.at(-1));
console.log(nums[5]);""",
            output="10 3\n30 30\nundefined",
            point="Last item: arr[arr.length - 1], or arr.at(-1).",
        ),
        Slide(
            title="Printing an array",
            text="An array can hold any mix of values. console.log shows it in square brackets, with strings in single quotes.",
            code=r"""const mixed = [1, "two", true, null];
console.log(mixed);
console.log(mixed.length);""",
            output="[ 1, 'two', true, null ]\n4",
            point="Arrays can mix types, though usually they hold one kind.",
        ),
        Slide(
            title="push and pop",
            text="push adds to the end and pop removes from the end, returning what it took. Together they make a stack: last in, first out.",
            code=r"""const stack = [];
stack.push("a");
stack.push("b", "c");
console.log(stack);
console.log(stack.pop());
console.log(stack);""",
            output="[ 'a', 'b', 'c' ]\nc\n[ 'a', 'b' ]",
            point="push and pop work on the end of the array.",
        ),
        Slide(
            title="shift and unshift",
            text="unshift adds to the front and shift removes from the front. They are slower on big arrays, because every other item has to move along.",
            code=r"""const queue = ["b", "c"];
queue.unshift("a");
console.log(queue);
console.log(queue.shift(), queue);""",
            output="[ 'a', 'b', 'c' ]\na [ 'b', 'c' ]",
            point="shift and unshift work on the front of the array.",
        ),
        Slide(
            title="Searching",
            text="includes answers yes or no. indexOf gives the first position and lastIndexOf the last, or -1 when the value is not there at all.",
            code=r"""const pets = ["cat", "dog", "cat"];
console.log(pets.includes("dog"));
console.log(pets.indexOf("cat"), pets.lastIndexOf("cat"));
console.log(pets.indexOf("fish"));""",
            output="true\n0 2\n-1",
            point="-1 from indexOf means not found.",
        ),
        Slide(
            title="slice copies a piece",
            text="slice(start, end) returns the items from start up to, but not including, end. Negative numbers count from the end. The original array is left alone.",
            code=r"""const a = [1, 2, 3, 4, 5];
console.log(a.slice(1, 3));
console.log(a.slice(-2));
console.log(a);""",
            output="[ 2, 3 ]\n[ 4, 5 ]\n[ 1, 2, 3, 4, 5 ]",
            point="slice never changes the array it is called on.",
        ),
        Slide(
            title="splice changes the array",
            text="splice(start, count, ...items) removes count items in place, returns them, and can insert new ones. Unlike slice, it changes the original.",
            code=r"""const a = ["a", "b", "c", "d"];
const removed = a.splice(1, 2);
console.log(removed);
console.log(a);
a.splice(1, 0, "x");
console.log(a);""",
            output="[ 'b', 'c' ]\n[ 'a', 'd' ]\n[ 'a', 'x', 'd' ]",
            point="slice copies, splice cuts. Easy to mix up: check which you mean.",
        ),
        Slide(
            title="split and join",
            text="split turns a string into an array at each separator. join glues an array back into one string with the separator you choose.",
            code=r"""const words = "red,green,blue".split(",");
console.log(words);
console.log(words.join(" + "));
console.log(words.length);""",
            output="[ 'red', 'green', 'blue' ]\nred + green + blue\n3",
            point="split: string to array. join: array to string.",
        ),
        Slide(
            title="Spread: copy and merge",
            text="...arr spreads an array's items out, inside a new array literal. That makes a copy, so changing the copy leaves the original alone.",
            code=r"""const a = [1, 2];
const b = [3, 4];
const both = [...a, ...b, 5];
const copy = [...a];
copy.push(99);
console.log(both);
console.log(a, copy);""",
            output="[ 1, 2, 3, 4, 5 ]\n[ 1, 2 ] [ 1, 2, 99 ]",
            point="[...arr] is a quick, shallow copy.",
        ),
        Slide(
            title="Arrays are shared, not copied",
            text="Assigning an array to a new name does not copy it: both names point at the same array. And === on arrays asks whether they are the same array, not equal contents.",
            code=r"""const a = [1, 2];
const b = a;
b.push(3);
console.log(a);
console.log(a === b, [1] === [1]);""",
            output="[ 1, 2, 3 ]\ntrue false",
            point="b = a shares the array. Copy it with [...a] if you need two.",
        ),
        Slide(
            title="sort compares as text",
            text="With no argument, sort turns numbers into strings and orders them alphabetically, so 100 comes before 9. Pass (x, y) => x - y to sort numbers. Capital letters sort before lower case.",
            code=r"""const nums = [10, 9, 1, 100];
console.log([...nums].sort());
console.log([...nums].sort((x, y) => x - y));
console.log(["bo", "Al", "cy"].sort());""",
            output="[ 1, 10, 100, 9 ]\n[ 1, 9, 10, 100 ]\n[ 'Al', 'bo', 'cy' ]",
            point="Always give sort a compare function for numbers.",
        ),
        Slide(
            title="Nested arrays and Array.from",
            text="An array can hold arrays, which makes a grid: grid[row][col]. Array.from builds an array of a given length from a function of each index.",
            code=r"""const grid = [[1, 2], [3, 4]];
console.log(grid[1][0]);
console.log(Array.from({ length: 4 }, (_, i) => i * i));
console.log([1, 2, 3].reverse());""",
            output="3\n[ 0, 1, 4, 9 ]\n[ 3, 2, 1 ]",
            point="grid[row][col] reads a cell of an array of arrays.",
        ),
    ),
)
