"""The React track: a shopping list built in React, a step at a time.

Twelve steps on a real page, like the To-do track (content_dom.py), but the code is
App.jsx: a React component, bundled with React by the server and mounted on the
page's #root (code_coach/react/canvas.py). JSX, then props, a list from an array,
state, a controlled input, a form that adds, updating one item without changing
the old one, removing one, values worked out from state, an effect that saves to
localStorage, an undo that remembers what was removed and where, and a sort that
leaves the list's own order alone. (A ref that focuses the box was tried for step
11: a check frame is hidden, and a hidden page's elements cannot take focus.)

Each step's starter is the step before's solution. A check plays the page in a
hidden frame (canvas/dom_harness.js), where every click and keystroke goes
through React's act, so the page has finished updating when the check reads it.
Checks read the page and localStorage, never the code: any way of writing it that
behaves right passes. tests/test_canvas_react.py holds every solution to its
check, every starter against it, and the usual mistakes to failing.
"""

from __future__ import annotations

from code_coach.canvas.content import Step

TRACK = "React"

HTML = '<div id="root"></div>'

CSS = """* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font: 16px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: #eef2f6;
  color: #1f2630;
}

.app {
  max-width: 440px;
  margin: 24px auto;
  padding: 20px 22px 18px;
  background: #ffffff;
  border: 1px solid #d9e0e8;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(20, 40, 70, 0.08);
}

h1 {
  margin: 0 0 6px;
  font-size: 28px;
}

.tip {
  margin: 0 0 12px;
  color: #5b6573;
  font-size: 14px;
}

ul {
  list-style: none;
  margin: 12px 0;
  padding: 0;
}

li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 4px;
  border-bottom: 1px solid #edf0f4;
}

li span {
  flex: 1;
}

button {
  font: inherit;
  padding: 4px 12px;
  border: 1px solid #b8c4d2;
  border-radius: 6px;
  background: #f5f8fb;
  cursor: pointer;
}

button:disabled {
  opacity: 0.45;
  cursor: default;
}

form {
  display: flex;
  gap: 8px;
  margin-top: 12px;
}

input {
  flex: 1;
  font: inherit;
  padding: 4px 8px;
  border: 1px solid #b8c4d2;
  border-radius: 6px;
}

#total {
  margin: 10px 0 0;
  color: #5b6573;
}
"""

# ── The program, step by step ────────────────────────────────────────────

_S0 = """export default function App() {
  return <h1>My app</h1>;
}
"""

_S1 = """export default function App() {
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
    </main>
  );
}
"""

_S2 = """function Item({ name, qty }) {
  return <li>{name} x {qty}</li>;
}

export default function App() {
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
      <ul id="list">
        <Item name="Milk" qty={2} />
        <Item name="Bread" qty={1} />
      </ul>
    </main>
  );
}
"""

_START = """const START = [
  { id: 1, name: "Milk", qty: 2 },
  { id: 2, name: "Bread", qty: 1 },
  { id: 3, name: "Eggs", qty: 12 },
];
"""

_S3 = _START + """
function Item({ name, qty }) {
  return <li>{name} x {qty}</li>;
}

export default function App() {
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
      <ul id="list">
        {START.map((item) => <Item key={item.id} name={item.name} qty={item.qty} />)}
      </ul>
    </main>
  );
}
"""

_S4 = 'import { useState } from "react";\n\n' + _START + """
function Item({ name, qty }) {
  return <li>{name} x {qty}</li>;
}

export default function App() {
  const [open, setOpen] = useState(true);
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
      <button id="toggle" onClick={() => setOpen(!open)}>
        {open ? "Hide list" : "Show list"}
      </button>
      {open && (
        <ul id="list">
          {START.map((item) => <Item key={item.id} name={item.name} qty={item.qty} />)}
        </ul>
      )}
    </main>
  );
}
"""

_S5 = 'import { useState } from "react";\n\n' + _START + """
function Item({ name, qty }) {
  return <li>{name} x {qty}</li>;
}

export default function App() {
  const [open, setOpen] = useState(true);
  const [items, setItems] = useState(START);
  const [text, setText] = useState("");
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
      <button id="toggle" onClick={() => setOpen(!open)}>
        {open ? "Hide list" : "Show list"}
      </button>
      {open && (
        <ul id="list">
          {items.map((item) => <Item key={item.id} name={item.name} qty={item.qty} />)}
        </ul>
      )}
      <form onSubmit={(e) => e.preventDefault()}>
        <input id="new" value={text} onChange={(e) => setText(e.target.value)} placeholder="Add an item" />
        <button id="add" disabled={text.trim() === ""}>Add</button>
      </form>
    </main>
  );
}
"""

_S6 = 'import { useState } from "react";\n\n' + _START + """
function Item({ name, qty }) {
  return <li>{name} x {qty}</li>;
}

export default function App() {
  const [open, setOpen] = useState(true);
  const [items, setItems] = useState(START);
  const [text, setText] = useState("");

  function add(e) {
    e.preventDefault();
    if (text.trim() === "") return;
    const id = Math.max(0, ...items.map((it) => it.id)) + 1;
    setItems([...items, { id, name: text.trim(), qty: 1 }]);
    setText("");
  }

  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
      <button id="toggle" onClick={() => setOpen(!open)}>
        {open ? "Hide list" : "Show list"}
      </button>
      {open && (
        <ul id="list">
          {items.map((item) => <Item key={item.id} name={item.name} qty={item.qty} />)}
        </ul>
      )}
      <form onSubmit={add}>
        <input id="new" value={text} onChange={(e) => setText(e.target.value)} placeholder="Add an item" />
        <button id="add" disabled={text.trim() === ""}>Add</button>
      </form>
    </main>
  );
}
"""

_ITEM_MORE = """function Item({ name, qty, onMore }) {
  return (
    <li>
      <span>{name} x {qty}</span>
      <button className="more" onClick={onMore}>+</button>
    </li>
  );
}
"""

_ITEM_REMOVE = """function Item({ name, qty, onMore, onRemove }) {
  return (
    <li>
      <span>{name} x {qty}</span>
      <button className="more" onClick={onMore}>+</button>
      <button className="remove" onClick={onRemove}>×</button>
    </li>
  );
}
"""

_ADD = """  function add(e) {
    e.preventDefault();
    if (text.trim() === "") return;
    const id = Math.max(0, ...items.map((it) => it.id)) + 1;
    setItems([...items, { id, name: text.trim(), qty: 1 }]);
    setText("");
  }
"""

_MORE = """  function more(id) {
    setItems(items.map((it) => (it.id === id ? { ...it, qty: it.qty + 1 } : it)));
  }
"""

_REMOVE = """  function remove(id) {
    setItems(items.filter((it) => it.id !== id));
  }
"""

_TOGGLE = """      <button id="toggle" onClick={() => setOpen(!open)}>
        {open ? "Hide list" : "Show list"}
      </button>
"""

_FORM = """      <form onSubmit={add}>
        <input id="new" value={text} onChange={(e) => setText(e.target.value)} placeholder="Add an item" />
        <button id="add" disabled={text.trim() === ""}>Add</button>
      </form>
"""

_S7 = 'import { useState } from "react";\n\n' + _START + "\n" + _ITEM_MORE + """
export default function App() {
  const [open, setOpen] = useState(true);
  const [items, setItems] = useState(START);
  const [text, setText] = useState("");

""" + _ADD + "\n" + _MORE + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + """      {open && (
        <ul id="list">
          {items.map((item) => (
            <Item key={item.id} name={item.name} qty={item.qty} onMore={() => more(item.id)} />
          ))}
        </ul>
      )}
""" + _FORM + """    </main>
  );
}
"""

_LIST_FULL = """      {open && (
        <ul id="list">
          {items.map((item) => (
            <Item
              key={item.id}
              name={item.name}
              qty={item.qty}
              onMore={() => more(item.id)}
              onRemove={() => remove(item.id)}
            />
          ))}
        </ul>
      )}
"""

_S8 = 'import { useState } from "react";\n\n' + _START + "\n" + _ITEM_REMOVE + """
export default function App() {
  const [open, setOpen] = useState(true);
  const [items, setItems] = useState(START);
  const [text, setText] = useState("");

""" + _ADD + "\n" + _MORE + "\n" + _REMOVE + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + _LIST_FULL + _FORM + """    </main>
  );
}
"""

_TOTALS = """  const count = items.length;
  const total = items.reduce((sum, it) => sum + it.qty, 0);
"""

_S9 = 'import { useState } from "react";\n\n' + _START + "\n" + _ITEM_REMOVE + """
export default function App() {
  const [open, setOpen] = useState(true);
  const [items, setItems] = useState(START);
  const [text, setText] = useState("");
""" + _TOTALS + "\n" + _ADD + "\n" + _MORE + "\n" + _REMOVE + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + _LIST_FULL + """      <p id="total">{count} items, {total} in all</p>
""" + _FORM + """    </main>
  );
}
"""

_LOAD = """  const [items, setItems] = useState(() => JSON.parse(localStorage.getItem("shopping")) ?? START);
"""

_SAVE = """  useEffect(() => {
    localStorage.setItem("shopping", JSON.stringify(items));
  }, [items]);
"""

_S10 = 'import { useEffect, useState } from "react";\n\n' + _START + "\n" + _ITEM_REMOVE + """
export default function App() {
  const [open, setOpen] = useState(true);
""" + _LOAD + """  const [text, setText] = useState("");
""" + _TOTALS + "\n" + _SAVE + "\n" + _ADD + "\n" + _MORE + "\n" + _REMOVE + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + _LIST_FULL + """      <p id="total">{count} items, {total} in all</p>
""" + _FORM + """    </main>
  );
}
"""

_REMOVE_UNDO = """  function remove(id) {
    const index = items.findIndex((it) => it.id === id);
    setLast({ item: items[index], index });
    setItems(items.filter((it) => it.id !== id));
  }

  function undo() {
    setItems([...items.slice(0, last.index), last.item, ...items.slice(last.index)]);
    setLast(null);
  }
"""

_UNDO_BUTTON = """      <button id="undo" disabled={!last} onClick={undo}>
        Undo
      </button>
"""

_S11 = 'import { useEffect, useState } from "react";\n\n' + _START + "\n" + _ITEM_REMOVE + """
export default function App() {
  const [open, setOpen] = useState(true);
""" + _LOAD + """  const [text, setText] = useState("");
  const [last, setLast] = useState(null);
""" + _TOTALS + "\n" + _SAVE + "\n" + _ADD + "\n" + _MORE + "\n" + _REMOVE_UNDO + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + _UNDO_BUTTON + _LIST_FULL + """      <p id="total">{count} items, {total} in all</p>
""" + _FORM + """    </main>
  );
}
"""

_S12 = 'import { useEffect, useState } from "react";\n\n' + _START + "\n" + _ITEM_REMOVE + """
export default function App() {
  const [open, setOpen] = useState(true);
""" + _LOAD + """  const [text, setText] = useState("");
  const [last, setLast] = useState(null);
  const [sorted, setSorted] = useState(false);
""" + _TOTALS + """  const shown = sorted ? [...items].sort((a, b) => a.name.localeCompare(b.name)) : items;

""" + _SAVE + "\n" + _ADD + "\n" + _MORE + "\n" + _REMOVE_UNDO + """
  return (
    <main className="app">
      <h1>Shopping list</h1>
      <p className="tip">What to buy:</p>
""" + _TOGGLE + _UNDO_BUTTON + """      <button id="sort" onClick={() => setSorted(!sorted)}>
        {sorted ? "As added" : "A to Z"}
      </button>
""" + _LIST_FULL.replace("{items.map(", "{shown.map(") + """      <p id="total">{count} items, {total} in all</p>
""" + _FORM + """    </main>
  );
}
"""

# ── The checks ───────────────────────────────────────────────────────────
# Shared by several: the list as it reads, a row at a time.

_ROWS = """const rows = () => $$("#list li").map((li) => (li.querySelector("span") || li).textContent.trim());
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const show = (xs) => JSON.stringify(xs);
"""

_CHECK1 = """expect(cc.text("h1") === "Shopping list", 'The heading should say "Shopping list" - it says ' + JSON.stringify(cc.text("h1")) + ".");
expect($("main.app"), 'Wrap everything in <main className="app"> - in JSX the attribute is className, not class.');
expect(cc.text(".tip") === "What to buy:", 'Under the heading, a <p className="tip"> that says "What to buy:".');
expect($("main.app > h1") && $("main.app > .tip"), "The heading and the tip both go inside the <main>.");
"""

_CHECK2 = _ROWS + """expect($("#list"), 'Put a <ul id="list"> inside the <main>, under the tip.');
const want = ["Milk x 2", "Bread x 1"];
expect(same(rows(), want), "The list should read " + show(want) + " - it reads " + show(rows()) + ". Use <Item name=\\"Milk\\" qty={2} />, and have Item show {name} x {qty}.");
expect(cc.text("h1") === "Shopping list", "Keep the heading.");
"""

_CHECK3 = _ROWS + """const want = ["Milk x 2", "Bread x 1", "Eggs x 12"];
expect(same(rows(), want), "The list should read " + show(want) + ", one <Item> per entry of START - it reads " + show(rows()) + ".");
"""

_CHECK4 = _ROWS + """expect($("#toggle"), 'Add a <button id="toggle"> above the list.');
expect(cc.text("#toggle") === "Hide list", 'While the list shows, the button says "Hide list" - it says ' + JSON.stringify(cc.text("#toggle")) + ".");
expect(rows().length === 3, "At first the list shows, with its three items.");
cc.click("#toggle");
expect(!$("#list"), "Clicking Hide list should take the <ul> off the page - it is still there. A plain variable does not do it: React only draws again when state changes.");
expect(cc.text("#toggle") === "Show list", 'With the list hidden the button says "Show list" - it says ' + JSON.stringify(cc.text("#toggle")) + ".");
cc.click("#toggle");
expect(rows().length === 3 && cc.text("#toggle") === "Hide list", "Clicking it again should bring the list back.");
"""

_CHECK5 = _ROWS + """expect($("#new") && $("#add"), 'Add a <form> with an <input id="new"> and a <button id="add">Add</button>.');
expect(rows().length === 3, "The list still shows its three items, now from state.");
expect($("#add").disabled, "While the box is empty, Add should be disabled: disabled={text.trim() === \\"\\"}.");
cc.type("#new", "Jam");
expect($("#new").value === "Jam", "Typing Jam should leave Jam in the box - it has " + JSON.stringify($("#new").value) + ". A box with value={text} needs onChange to set text, or React keeps putting the old value back.");
expect(!$("#add").disabled, "With Jam typed, Add should be enabled.");
cc.type("#new", "   ");
expect($("#add").disabled, "Spaces alone are not an item: Add should be disabled again (trim it).");
"""

_CHECK6 = _ROWS + """cc.type("#new", "Jam");
cc.enter("#new");
expect(rows().length === 4, "Typing Jam and pressing Enter should add a fourth item - there are " + rows().length + ". The form's onSubmit runs add; set a NEW array, [...items, ...].");
expect(rows()[3] === "Jam x 1", 'The new item reads "Jam x 1" - it reads ' + JSON.stringify(rows()[3]) + ".");
expect($("#new").value === "", "After adding, empty the box: setText(\\"\\").");
cc.type("#new", "Tea");
cc.click("#add");
expect(rows().length === 5 && rows()[4] === "Tea x 1", "Clicking Add should add Tea too - the list reads " + show(rows()) + ".");
cc.type("#new", "  ");
cc.enter("#new");
expect(rows().length === 5, "Spaces alone should add nothing.");
expect(same(rows().slice(0, 3), ["Milk x 2", "Bread x 1", "Eggs x 12"]), "The first three items stay as they were.");
"""

_CHECK7 = _ROWS + """const more = (i) => {
  const li = $$("#list li")[i];
  expect(li && li.querySelector(".more"), 'Give each Item a <button className="more">+</button> after its text, and put the text in a <span>.');
  cc.click(li.querySelector(".more"), "the + on " + rows()[i]);
};
expect(same(rows(), ["Milk x 2", "Bread x 1", "Eggs x 12"]), 'Each row\\'s <span> should read like "Milk x 2" - they read ' + show(rows()) + ".");
more(1);
more(1);
expect(rows()[1] === "Bread x 3", "Two clicks on Bread's + should make it Bread x 3 - it is " + JSON.stringify(rows()[1]) + ". Changing the item and setting the same array changes nothing on screen: map to a new array with a new object for Bread.");
expect(rows()[0] === "Milk x 2" && rows()[2] === "Eggs x 12", "Only Bread changes - the list reads " + show(rows()) + ".");
cc.type("#new", "Jam");
cc.enter("#new");
more(3);
expect(rows()[3] === "Jam x 2", "An item you added gets a + too: Jam x 2 after one click - it reads " + JSON.stringify(rows()[3]) + ".");
"""

_CHECK8 = _ROWS + """const remove = (name) => {
  const li = $$("#list li").find((x) => (x.querySelector("span") || x).textContent.trim().startsWith(name + " x"));
  expect(li, "There is no row for " + name + " to remove.");
  const button = li.querySelector(".remove");
  expect(button, 'Give each Item a <button className="remove">×</button>, which calls onRemove.');
  cc.click(button, "the × on " + name);
};
remove("Bread");
expect(same(rows(), ["Milk x 2", "Eggs x 12"]), "Removing Bread should leave Milk and Eggs - the list reads " + show(rows()) + ". filter makes a new array without it.");
cc.type("#new", "Jam");
cc.enter("#new");
remove("Milk");
expect(same(rows(), ["Eggs x 12", "Jam x 1"]), "Removing Milk after adding Jam should leave Eggs and Jam - the list reads " + show(rows()) + ".");
const plus = $$("#list li")[0].querySelector(".more");
cc.click(plus, "the + on Eggs");
expect(rows()[0] === "Eggs x 13", "+ still works after a removal - Eggs reads " + JSON.stringify(rows()[0]) + ".");
"""

_CHECK9 = """const total = () => cc.text("#total");
expect($("#total"), 'Add a <p id="total"> under the list.');
expect(total() === "3 items, 15 in all", 'It should say "3 items, 15 in all" - it says ' + JSON.stringify(total()) + ". Work both numbers out from items while rendering.");
cc.click($$("#list li")[0].querySelector(".more"), "the + on Milk");
expect(total() === "3 items, 16 in all", 'After one + on Milk: "3 items, 16 in all" - it says ' + JSON.stringify(total()) + ". Numbers worked out from state are never out of date.");
cc.click($$("#list li")[2].querySelector(".remove"), "the × on Eggs");
expect(total() === "2 items, 4 in all", 'After removing Eggs: "2 items, 4 in all" - it says ' + JSON.stringify(total()) + ".");
cc.type("#new", "Jam");
cc.enter("#new");
expect(total() === "3 items, 5 in all", 'After adding Jam: "3 items, 5 in all" - it says ' + JSON.stringify(total()) + ".");
"""

_CHECK10 = _ROWS + """expect(same(rows(), ["Milk x 2", "Bread x 1", "Eggs x 12"]), "With nothing saved yet, the list starts as START - it reads " + show(rows()) + ".");
cc.type("#new", "Jam");
cc.enter("#new");
cc.click($$("#list li")[1].querySelector(".remove"), "the × on Bread");
let saved = null;
try {
  saved = JSON.parse(localStorage.getItem("shopping"));
} catch (e) {
  expect(false, 'localStorage "shopping" should hold JSON.stringify(items) - it holds ' + JSON.stringify(localStorage.getItem("shopping")) + ".");
}
expect(Array.isArray(saved) && saved.map((it) => it.name).join(",") === "Milk,Eggs,Jam", 'After the changes, localStorage "shopping" should hold the list as JSON: Milk, Eggs, Jam - it holds ' + JSON.stringify(localStorage.getItem("shopping")) + ". Save it in an effect that runs when items changes.");
await cc.reload();
expect(same(rows(), ["Milk x 2", "Eggs x 12", "Jam x 1"]), "After a reload the list should come back from localStorage - it reads " + show(rows()) + ". Start the state from what was saved: useState(() => JSON.parse(localStorage.getItem(\\"shopping\\")) ?? START).");
expect(cc.text("#total") === "3 items, 15 in all", "The total comes back with it - it says " + JSON.stringify(cc.text("#total")) + ".");
"""

_CHECK11 = _ROWS + """const remove = (name) => {
  const li = $$("#list li").find((x) => (x.querySelector("span") || x).textContent.trim().startsWith(name + " x"));
  expect(li, "There is no row for " + name + " to remove.");
  cc.click(li.querySelector(".remove"), "the × on " + name);
};
expect($("#undo"), 'Add a <button id="undo">Undo</button> after Hide list.');
expect($("#undo").disabled, "With nothing removed yet, Undo should be disabled: disabled={!last}.");
remove("Bread");
expect(!$("#undo").disabled, "After a removal, Undo should be enabled.");
cc.click("#undo");
expect(same(rows(), ["Milk x 2", "Bread x 1", "Eggs x 12"]), "Undo should put Bread back where it was, between Milk and Eggs - the list reads " + show(rows()) + ". Keep its index too, and put it back with slice: [...items.slice(0, i), item, ...items.slice(i)].");
expect($("#undo").disabled, "Once used, Undo is disabled again: there is nothing left to undo.");
remove("Eggs");
remove("Milk");
cc.click("#undo");
expect(same(rows(), ["Milk x 2", "Bread x 1"]), "Undo brings back the LAST removal only: Milk, at the top - the list reads " + show(rows()) + ".");
expect(cc.text("#total") === "2 items, 3 in all", "The total follows - it says " + JSON.stringify(cc.text("#total")) + ".");
"""

_CHECK12 = _ROWS + """const names = () => rows().map((r) => r.split(" x ")[0]);
const stored = () => (JSON.parse(localStorage.getItem("shopping")) || []).map((it) => it.name);
expect($("#sort"), 'Add a <button id="sort"> beside Hide list.');
expect(cc.text("#sort") === "A to Z", 'It starts out saying "A to Z" - it says ' + JSON.stringify(cc.text("#sort")) + ".");
cc.click("#sort");
expect(same(names(), ["Bread", "Eggs", "Milk"]), "A to Z should show Bread, Eggs, Milk - it shows " + show(names()) + ".");
expect(cc.text("#sort") === "As added", 'While sorted the button says "As added" - it says ' + JSON.stringify(cc.text("#sort")) + ".");
expect(same(stored(), ["Milk", "Bread", "Eggs"]), "Sorting is only how it is shown: the saved list keeps its own order, Milk, Bread, Eggs - it is " + show(stored()) + ".");
cc.type("#new", "Apple");
cc.enter("#new");
expect(same(names(), ["Apple", "Bread", "Eggs", "Milk"]), "Apple, added while sorted, shows first - the list shows " + show(names()) + ".");
expect(same(stored(), ["Milk", "Bread", "Eggs", "Apple"]), "but it is saved last - the saved list is " + show(stored()) + ".");
cc.click("#sort");
expect(same(names(), ["Milk", "Bread", "Eggs", "Apple"]), "As added should show the list in its own order again - it shows " + show(names()) + ". sort() changes the array it is called on, and that array is your state: sort a copy, [...items].sort(...).");
"""

REACT_STEPS: tuple[Step, ...] = (
    Step(
        id="react-01-jsx",
        title="A component returns JSX",
        teaches=(
            "This track builds a shopping list in React. The editor is App.jsx: React calls the function you "
            "export default, and puts what it returns on the page, in the <div id=\"root\"> of index.html. What it "
            "returns is JSX - HTML-like tags inside JavaScript. Two rules catch everyone: a component returns ONE "
            "element, so wrap several in a <main> (the parentheses let it run over lines), and the class "
            "attribute is written className, because class is a JavaScript word."
        ),
        goal='Return a <main className="app"> holding an <h1> that says "Shopping list" and a <p className="tip"> that says "What to buy:".',
        starter=_S0,
        solution=_S1,
        check=_CHECK1,
        hint='return (<main className="app"><h1>Shopping list</h1><p className="tip">What to buy:</p></main>);',
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-02-props",
        title="A component of your own, with props",
        teaches=(
            "A component is a function whose name starts with a capital letter, used like a tag: <Item />. The "
            "attributes you give it arrive as one object, its props: <Item name=\"Milk\" qty={2} /> calls Item "
            "with { name: \"Milk\", qty: 2 }. Quotes give a string; braces give any JavaScript value, so qty={2} is "
            "the number 2. Inside the JSX, {name} puts a value on the page. Unpacking the props in the parameter, "
            "function Item({ name, qty }), is the usual way to write it."
        ),
        goal='Write function Item({ name, qty }) that returns <li>{name} x {qty}</li>, and show a <ul id="list"> under the tip with Milk (2) and Bread (1).',
        starter=_S1,
        solution=_S2,
        check=_CHECK2,
        hint='<ul id="list"><Item name="Milk" qty={2} /><Item name="Bread" qty={1} /></ul>',
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-03-list",
        title="A list from an array",
        teaches=(
            "Lists come from data. An array of JSX elements is drawn one after another, so map turns each entry "
            "into an <Item>. Each one needs a key: a value that tells React which entry is which between renders, "
            "so it can keep, move or drop the right element. Use something that belongs to the entry - an id - and "
            "not its position in the array. The starter has the data: START, an array of three objects."
        ),
        goal="Add START (Milk 2, Bread 1, Eggs 12, with ids 1 to 3) and draw the list from it with map, one <Item key={item.id} ... /> per entry.",
        starter=_S2,
        solution=_S3,
        check=_CHECK3,
        hint="{START.map((item) => <Item key={item.id} name={item.name} qty={item.qty} />)}",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-04-state",
        title="State: show and hide",
        teaches=(
            "A component's function runs again every time React draws it, so an ordinary variable starts over "
            "each time - and changing one does not make React draw again. State is a value React keeps for you "
            "between draws: const [open, setOpen] = useState(true) gives the current value and a function to "
            "change it, and calling setOpen asks React to draw the component again with the new value. "
            "onClick={() => setOpen(!open)} hands React a function to call on each click. {open && (...)} draws "
            "the list only while open is true."
        ),
        goal='Add a <button id="toggle"> above the list that says "Hide list" while the list shows and "Show list" while it is hidden, and hides and shows the <ul> when clicked.',
        starter=_S3,
        solution=_S4,
        check=_CHECK4,
        hint='import { useState } from "react";  const [open, setOpen] = useState(true);  {open && (<ul id="list">...</ul>)}',
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-05-input",
        title="A box React controls",
        teaches=(
            "The list will change, so it moves into state too: useState(START), and the <ul> maps items. A text "
            "box is 'controlled' when React holds what is in it: value={text} puts the state in the box, and "
            "onChange={(e) => setText(e.target.value)} puts each keystroke back into the state. With value and no "
            "onChange, React keeps putting the old value back and nothing can be typed. Because the text is state, "
            "the rest of the page can use it as you type - here to switch the Add button off while the box is "
            "empty. A <form> sends the page away when it is submitted, so for now its onSubmit just stops that "
            "with e.preventDefault()."
        ),
        goal='Keep the list in state, and under it add <form onSubmit={(e) => e.preventDefault()}> with <input id="new"> controlled by a text state and <button id="add">Add</button>, disabled while the text (trimmed) is empty.',
        starter=_S4,
        solution=_S5,
        check=_CHECK5,
        hint='<input id="new" value={text} onChange={(e) => setText(e.target.value)} />  <button id="add" disabled={text.trim() === ""}>Add</button>',
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-06-add",
        title="Add to the list",
        teaches=(
            "React decides whether state changed by asking: is it the same value as before? For an array, 'the "
            "same' means the same array, whatever is inside. So items.push(x) followed by setItems(items) hands "
            "back the array React already has, and nothing is drawn. Make a new one instead: [...items, x] copies "
            "the old entries into a new array with x on the end. The form's onSubmit runs on Enter and on the Add "
            "button alike: stop the page going away, skip blank text, give the new item an id one more than the "
            "biggest, add it, and empty the box."
        ),
        goal="Write add(e) and use it as the form's onSubmit: add the trimmed text as a new item with qty 1 and a new id, then empty the box. Blank text adds nothing.",
        starter=_S5,
        solution=_S6,
        check=_CHECK6,
        hint="setItems([...items, { id, name: text.trim(), qty: 1 }]);  setText(\"\");",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-07-update",
        title="Change one item",
        teaches=(
            "A parent passes a function down as a prop, and the child calls it: <Item onMore={() => more(item.id)} /> "
            "and, in Item, <button onClick={onMore}>. To change one entry, never change the object in place - React "
            "would see the same array and draw nothing. map makes a new array, and for the entry that changes, "
            "{ ...it, qty: it.qty + 1 } makes a new object with everything the old one had and the new qty. Every "
            "other entry is passed through as it is."
        ),
        goal='Give Item an onMore prop and a <button className="more">+</button> after its text (put the text in a <span>), and make + add one to that item\'s qty.',
        starter=_S6,
        solution=_S7,
        check=_CHECK7,
        hint="setItems(items.map((it) => (it.id === id ? { ...it, qty: it.qty + 1 } : it)));",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-08-remove",
        title="Remove one item",
        teaches=(
            "filter keeps the entries a test says yes to and makes a new array of them, so it is how an entry "
            "leaves the list: items.filter((it) => it.id !== id). splice would cut it out of the array React "
            "already holds - the same mistake as push. Because each <Item> has a key from its id, React knows "
            "which row went and leaves the others as they are. Long JSX can be spread over lines: one prop a line "
            "is easier to read."
        ),
        goal='Give Item an onRemove prop and a <button className="remove">×</button> after the +, and make × take that item out of the list.',
        starter=_S7,
        solution=_S8,
        check=_CHECK8,
        hint="setItems(items.filter((it) => it.id !== id));",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-09-derived",
        title="Work it out, don't store it",
        teaches=(
            "How many items there are, and how many things in all, are not new facts: they follow from items. "
            "Work them out while rendering - const count = items.length, a reduce for the total - and they can "
            "never disagree with the list. Keeping them in state of their own means remembering to update them in "
            "every place the list changes, and one day forgetting. If working something out is slow, useMemo can "
            "keep the answer; a sum of a short list is not slow."
        ),
        goal='Under the list, add <p id="total"> that says "3 items, 15 in all" for the starting list, and stays right as items are added, changed and removed.',
        starter=_S8,
        solution=_S9,
        check=_CHECK9,
        hint="const total = items.reduce((sum, it) => sum + it.qty, 0);  <p id=\"total\">{count} items, {total} in all</p>",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-10-storage",
        title="Save it: an effect",
        teaches=(
            "Drawing should only work out the page. Anything else - talking to localStorage, a server, a timer - "
            "is an effect: useEffect(() => { ... }, [items]) runs after React has drawn, and again whenever items "
            "is a new value. That is the place to save. To load, give useState a FUNCTION: "
            "useState(() => JSON.parse(localStorage.getItem(\"shopping\")) ?? START) runs it once, on the first draw "
            "only; JSON.parse(null) is null, so ?? START covers the first visit. The check reloads the page to see "
            "the list come back."
        ),
        goal='Save items to localStorage under "shopping" (as JSON) whenever they change, and start the list from what was saved, or START when nothing was.',
        starter=_S9,
        solution=_S10,
        check=_CHECK10,
        hint='useEffect(() => { localStorage.setItem("shopping", JSON.stringify(items)); }, [items]);',
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-11-undo",
        title="Undo a removal",
        teaches=(
            "State can hold any value, an object included, and null for 'nothing'. To undo a removal, remember "
            "what was removed AND where: setLast({ item, index }) in remove, with index from findIndex. Undo puts "
            "it back in a new array built round that spot - items.slice(0, index), then the item, then "
            "items.slice(index) - and sets last back to null, which also switches the button off through "
            "disabled={!last}. Two pieces of state set in one click are drawn together, once."
        ),
        goal='Add a <button id="undo">Undo</button> after Hide list, disabled until something is removed, that puts the last removed item back where it was.',
        starter=_S10,
        solution=_S11,
        check=_CHECK11,
        hint="setItems([...items.slice(0, last.index), last.item, ...items.slice(last.index)]);  setLast(null);",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
    Step(
        id="react-12-sort",
        title="Sort the view, not the list",
        teaches=(
            "A sorted view is another thing to work out while rendering: a sorted state (true or false) and "
            "const shown = sorted ? ... : items, then map shown. The trap is sort itself: items.sort(...) sorts "
            "the array it is called on, and that array is your state - so the saved order is gone, and since it "
            "is still the same array React may not even draw. Sort a copy: [...items].sort((a, b) => "
            "a.name.localeCompare(b.name)). New items still go on the end of items, and the view sorts them in."
        ),
        goal='Add a <button id="sort"> after Hide list that says "A to Z", and while sorted shows the list by name and says "As added". The saved list keeps its own order.',
        starter=_S11,
        solution=_S12,
        check=_CHECK12,
        hint="const shown = sorted ? [...items].sort((a, b) => a.name.localeCompare(b.name)) : items;",
        track=TRACK, html=HTML, css=CSS, surface="react",
    ),
)
