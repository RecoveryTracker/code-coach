"""React Basics: a passive deck. Every `output` was worked out by hand; tests/test_slides.py mounts each example in
React 19 (tests/react_oracle.py) and requires the HTML it renders, or what it logs, to be exactly that."""

from __future__ import annotations

from . import Deck, Slide

#: After the JavaScript decks: React is learned once JavaScript is.
ORDER = 90

DECK = Deck(
    id="react-basics",
    title="React Basics: Components and JSX",
    language="javascript",
    blurb="Components as functions, JSX and its braces, fragments, props, children, conditions, lists and keys. "
          "Each output is the HTML the component puts in the page.",
    slides=(
        Slide(
            title="A component is a function",
            text="A React component is a function whose name starts with a capital letter and which returns "
                 "what to show. The output below is the HTML React puts in the page.",
            code=r"""export default function App() {
  return <h1>Hello, React</h1>;
}""",
            output="<h1>Hello, React</h1>",
            point="Capital name, returns JSX: that is a component.",
        ),
        Slide(
            title="Braces hold JavaScript",
            text="JSX looks like HTML but it is JavaScript. Inside braces you can put any expression, and its "
                 "value is shown as text.",
            code=r"""const name = "Ada";

export default function App() {
  return <p>Hi {name}, 2 + 2 is {2 + 2}</p>;
}""",
            output="<p>Hi Ada, 2 + 2 is 4</p>",
            point="Outside braces is text; inside braces is JavaScript.",
        ),
        Slide(
            title="One root, or a fragment",
            text="A component returns one thing. To return several elements without wrapping them in a div, "
                 "group them in a fragment, written <> and </>. It leaves nothing in the page.",
            code=r"""export default function App() {
  return (
    <>
      <h1>Title</h1>
      <p>Body</p>
    </>
  );
}""",
            output="<h1>Title</h1><p>Body</p>",
            point="<>...</> groups elements and adds no element of its own.",
        ),
        Slide(
            title="className, not class",
            text="class and for are reserved words in JavaScript, so JSX spells them className and htmlFor. "
                 "React writes the real HTML names into the page.",
            code=r"""export default function App() {
  return <p className="note">Saved</p>;
}""",
            output='<p class="note">Saved</p>',
            point="className in JSX, class in the page.",
        ),
        Slide(
            title="Components use components",
            text="Once written, a component is used like a tag, as many times as you like. Tags with nothing "
                 "inside close themselves with />.",
            code=r"""function Avatar() {
  return <img alt="Ada" src="ada.png" />;
}

export default function App() {
  return <div><Avatar /><Avatar /></div>;
}""",
            output='<div><img alt="Ada" src="ada.png"><img alt="Ada" src="ada.png"></div>',
            point="Build big screens out of small components.",
        ),
        Slide(
            title="Props pass data in",
            text="Attributes on a component become one object, its props. Destructuring in the parameter list "
                 "picks out the ones it needs.",
            code=r"""function Greet({ name }) {
  return <p>Hello, {name}</p>;
}

export default function App() {
  return <><Greet name="Ada" /><Greet name="Linus" /></>;
}""",
            output="<p>Hello, Ada</p><p>Hello, Linus</p>",
            point="Props are a component's arguments.",
        ),
        Slide(
            title="Quotes make strings",
            text="A prop in quotes is always a string. For a number, a boolean, an object or a function, use "
                 "braces. The second Sum joins two strings.",
            code=r"""function Sum({ a, b }) {
  return <p>{a + b}</p>;
}

export default function App() {
  return <><Sum a={1} b={2} /><Sum a="1" b="2" /></>;
}""",
            output="<p>3</p><p>12</p>",
            point='a={1} is a number; a="1" is a string.',
        ),
        Slide(
            title="children",
            text="Whatever sits between a component's opening and closing tags arrives as the children prop. "
                 "Put {children} where it should appear.",
            code=r"""function Box({ children }) {
  return <div className="box">{children}</div>;
}

export default function App() {
  return <Box><b>Inside</b></Box>;
}""",
            output='<div class="box"><b>Inside</b></div>',
            point="children lets a component wrap other content.",
        ),
        Slide(
            title="Conditions with ? :",
            text="JSX has no if, but braces take any expression, so the ternary operator picks between two "
                 "things. A prop written alone, like online, means true.",
            code=r"""function Status({ online }) {
  return <p>{online ? "Online" : "Away"}</p>;
}

export default function App() {
  return <><Status online /><Status online={false} /></>;
}""",
            output="<p>Online</p><p>Away</p>",
            point="cond ? a : b inside braces; a bare prop is true.",
        ),
        Slide(
            title="&& and the 0 trap",
            text="a && b shows b when a is true, and nothing when a is false. But 0 is a number, and React "
                 "shows numbers, so the second line prints 0.",
            code=r"""export default function App() {
  const count = 0;
  return (
    <div>
      {count > 0 && <p>{count} new</p>}
      {count && <p>{count} new</p>}
    </div>
  );
}""",
            output="<div>0</div>",
            point="Put a real true or false on the left of &&.",
        ),
        Slide(
            title="Lists with map and key",
            text="map turns an array of data into an array of elements, and React shows them in order. Each "
                 "one needs a key that is unique among its siblings; the key never reaches the page.",
            code=r"""const pets = ["cat", "dog"];

export default function App() {
  return <ul>{pets.map((p) => <li key={p}>{p}</li>)}</ul>;
}""",
            output="<ul><li>cat</li><li>dog</li></ul>",
            point="map for lists, and a stable key on each item.",
        ),
        Slide(
            title="Text is never HTML",
            text="A string in braces is put in the page as text, so tags inside it are shown, not obeyed. "
                 "That is why user input cannot inject markup into a React page.",
            code=r"""export default function App() {
  return <p>{"<i>hi</i>"}</p>;
}""",
            output="<p>&lt;i&gt;hi&lt;/i&gt;</p>",
            point="React escapes text for you.",
        ),
    ),
)
