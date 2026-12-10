"""Objects (JavaScript): a passive deck. Every `output` was worked out by hand and
tests/test_slides.py runs each `code` with node and requires the two to agree."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 42

DECK = Deck(
    id="js-objects",
    title="Objects",
    language="javascript",
    blurb="Fields and keys, adding and deleting, methods, nesting, keys/values/entries, destructuring, spread and JSON.",
    slides=(
        Slide(
            title="Fields by name",
            text="An object groups related values under names, called keys. Read a field with a dot. A field that is not there gives undefined.",
            code=r"""const user = { name: "Ada", age: 36 };
console.log(user.name, user.age);
console.log(user.email);
console.log(user);""",
            output="Ada 36\nundefined\n{ name: 'Ada', age: 36 }",
            point="obj.key reads a field; a missing key is undefined.",
        ),
        Slide(
            title="Adding, changing, deleting",
            text="Assign to a field to change it, or to create it if it is new. delete removes a field. This works on a const object too: const only fixes which object the name points at.",
            code=r"""const user = { name: "Ada", age: 36 };
user.age = 37;
user.city = "Leeds";
delete user.city;
console.log(user);""",
            output="{ name: 'Ada', age: 37 }",
            point="A const object can still have its fields changed.",
        ),
        Slide(
            title="Brackets for computed keys",
            text="obj[expr] reads the key held in a variable. In a literal, [expr]: value makes a key from an expression.",
            code=r"""const user = { name: "Ada", age: 36 };
const field = "age";
console.log(user[field]);
const key = "score";
const row = { [key]: 10, [key + "Max"]: 50 };
console.log(row);""",
            output="36\n{ score: 10, scoreMax: 50 }",
            point="Use brackets when the key name is in a variable.",
        ),
        Slide(
            title="Shorthand and methods",
            text="{ name } is short for { name: name }. A function stored in an object is a method, and inside it this is the object it was called on.",
            code=r"""const name = "Ada";
const age = 36;
const person = {
  name,
  age,
  greet() { return `Hi, I'm ${this.name}`; },
};
console.log(person.greet());""",
            output="Hi, I'm Ada",
            point="Methods use this to reach the rest of their object.",
        ),
        Slide(
            title="Nested data",
            text="Objects and arrays nest inside each other, which is how most real data looks. Chain dots and brackets to reach inside.",
            code=r"""const order = {
  id: 7,
  customer: { name: "Ada", address: { city: "Leeds" } },
  items: ["pen", "book"],
};
console.log(order.customer.address.city);
console.log(order.items[1], order.items.length);""",
            output="Leeds\nbook 2",
            point="Follow the path one step at a time: a.b.c[0].",
        ),
        Slide(
            title="keys, values, entries",
            text="Object.keys, Object.values and Object.entries turn an object into arrays, so you can loop over it or use array methods on it.",
            code=r"""const stock = { pens: 4, books: 0 };
console.log(Object.keys(stock));
console.log(Object.values(stock));
console.log(Object.entries(stock));""",
            output="[ 'pens', 'books' ]\n[ 4, 0 ]\n[ [ 'pens', 4 ], [ 'books', 0 ] ]",
            point="entries() gives [key, value] pairs.",
        ),
        Slide(
            title="Does it have that key?",
            text="in and Object.hasOwn check whether a key exists. Checking the value instead fails when the value is 0, an empty string or false.",
            code=r"""const stock = { pens: 4, books: 0 };
console.log("pens" in stock, "maps" in stock);
console.log(Object.hasOwn(stock, "books"));
console.log(stock.books ? "have books" : "no books?");""",
            output="true false\ntrue\nno books?",
            point="Test for a key with in or hasOwn, not by its value.",
        ),
        Slide(
            title="Destructuring an object",
            text="const { a, b } = obj copies fields into variables of the same name. You can rename one with a colon and give a default with =.",
            code=r"""const user = { name: "Ada", age: 36 };
const { name, age: years, city = "unknown" } = user;
console.log(name, years, city);""",
            output="Ada 36 unknown",
            point="{ key: newName = default } unpacks, renames and defaults.",
        ),
        Slide(
            title="Spread to copy and merge",
            text="{ ...a, ...b } makes a new object with a's fields, then b's on top. Later fields win, which makes it perfect for defaults plus overrides.",
            code=r"""const defaults = { theme: "light", size: 12 };
const prefs = { size: 16 };
const settings = { ...defaults, ...prefs };
console.log(settings);
console.log(defaults.size);""",
            output="{ theme: 'light', size: 16 }\n12",
            point="Later spreads overwrite earlier ones.",
        ),
        Slide(
            title="Objects are shared",
            text="b = a does not copy the object; both names point at one object. A spread copy is a separate object, so changing it leaves the first alone.",
            code=r"""const a = { n: 1 };
const b = a;
b.n = 2;
console.log(a.n);
const c = { ...a };
c.n = 3;
console.log(a.n, c.n);""",
            output="2\n2 3",
            point="Assignment shares an object; spread copies it.",
        ),
        Slide(
            title="Arrays of objects",
            text="A list of records is the shape of most data: users, products, messages. Loop over the array and read each object's fields.",
            code=r"""const users = [
  { name: "Ada", age: 36 },
  { name: "Linus", age: 28 },
];
for (const u of users) {
  console.log(`${u.name} (${u.age})`);
}""",
            output="Ada (36)\nLinus (28)",
            point="An array of objects is a table: rows of named fields.",
        ),
        Slide(
            title="JSON",
            text="JSON is the text format for sending data. JSON.stringify turns an object into JSON text, and JSON.parse turns the text back into an object.",
            code=r"""const user = { name: "Ada", tags: ["js"] };
const text = JSON.stringify(user);
console.log(text);
const back = JSON.parse(text);
console.log(back.tags[0], back === user);""",
            output='{"name":"Ada","tags":["js"]}\njs false',
            point="stringify to send or save; parse to read it back.",
        ),
    ),
)
