"""The React Quiz: traps in how React renders, batches, runs effects and keeps state.

Every card is a React module run in React 19 (development build) in headless Chrome by code_coach/react/runner.py.
It prints what it console.logs, or when it logs nothing, the HTML its component renders. A card prints one line, so a
card about order collects the steps in an array and App logs them once from its own effect, which React runs after
every child's. tests/test_gotchas_langs.py runs every card for real.
"""

from code_coach.gotchas.items import make

q = make("react")

ITEMS = [
    q("zero-and", """
        export default function App() {
          const count = 0;
          return <p>{count && "new"}</p>;
        }
    """, "<p>0</p>", ["<p></p>", "<p>new</p>", "<p>false</p>"],
      "0 && x is 0, and React renders numbers.",
      """count && "new" gives count when count is falsy, so the braces hold 0. React renders only true, false,
      null and undefined as nothing; a number is text. Write count > 0 && "new"."""),

    q("three-sets", """
        import { useEffect, useState } from "react";

        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => {
            setN(n + 1);
            setN(n + 1);
            setN(n + 1);
          }, []);
          return <p>{n}</p>;
        }
    """, "<p>1</p>", ["<p>3</p>", "<p>0</p>", "<p>2</p>"],
      "n is 0 in all three calls.",
      """n is a constant of the render the effect came from, so each line asks for 0 + 1. The three updates are
      batched into one render, which shows 1."""),

    q("updaters", """
        import { useEffect, useState } from "react";

        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => {
            setN((m) => m + 1);
            setN((m) => m + 1);
            setN((m) => m + 1);
          }, []);
          return <p>{n}</p>;
        }
    """, "<p>3</p>", ["<p>1</p>", "<p>0</p>", "<p>6</p>"],
      "Updater functions are chained.",
      """A function passed to a setter is queued and given the result of the one before: 0, 1, 2, 3. Use one
      whenever the next value comes from the last."""),

    q("effect-order", """
        import { useEffect } from "react";
        const order = [];

        function Kid({ name }) {
          order.push("render " + name);
          useEffect(() => { order.push("effect " + name); }, []);
          return null;
        }
        export default function App() {
          order.push("render App");
          useEffect(() => console.log(order.join(", ")), []);
          return <><Kid name="A" /><Kid name="B" /></>;
        }
    """, "render App, render A, render B, effect A, effect B",
      ["render App, render A, effect A, render B, effect B",
       "render A, render B, render App, effect A, effect B",
       "render App, render A, render B, effect B, effect A"],
      "Render top down, effects after the whole tree, children first.",
      """React renders App, then its children in order. Only once every component is in the page does it run
      effects: the children's, in order, then App's, which is the one that logs."""),

    q("nothing-renders", """
        export default function App() {
          return <p>{true}{null}{false}{undefined}{"ok"}{2 * 3}</p>;
        }
    """, "<p>ok6</p>",
      ["<p>truenullfalseundefinedok6</p>", "<p>trueok6</p>", "<p>ok2 * 3</p>"],
      "Booleans, null and undefined render as nothing.",
      """React skips true, false, null and undefined, which is what lets a condition sit inside JSX. Strings and
      numbers render as text, and the expression is worked out first."""),

    q("class-name", """
        export default function App() {
          return <label className="big" htmlFor="age">Age</label>;
        }
    """, '<label class="big" for="age">Age</label>',
      ['<label classname="big" htmlfor="age">Age</label>',
       '<label className="big" htmlFor="age">Age</label>',
       '<label class="big">Age</label>'],
      "JSX spells them className and htmlFor; the page gets class and for.",
      """class and for are reserved words in JavaScript, so JSX uses className and htmlFor. React writes the
      real HTML attribute names into the page."""),

    q("string-prop", """
        function Add({ n }) {
          return <b>{n + 1}</b>;
        }

        export default function App() {
          return <Add n="2" />;
        }
    """, "<b>21</b>", ["<b>3</b>", "<b>NaN</b>", "<b>2 + 1</b>"],
      "A prop in quotes is a string.",
      """n="2" passes the string "2", and "2" + 1 joins strings. Pass a number in braces: n={2}."""),

    q("default-null", """
        function Hi({ name = "friend" }) {
          return <p>Hi {name}</p>;
        }

        export default function App() {
          return <Hi name={null} />;
        }
    """, "<p>Hi </p>", ["<p>Hi friend</p>", "<p>Hi null</p>", "<p>Hi undefined</p>"],
      "A default is used only for undefined.",
      """Destructuring defaults apply when the value is undefined. null is a value, so name is null, and null
      renders as nothing, leaving "Hi " and its space."""),

    q("no-memo", """
        import { useEffect, useState } from "react";
        let kid = 0;

        function Kid() {
          kid++;
          return null;
        }
        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => setN(1), []);
          useEffect(() => { if (n === 1) console.log(kid); }, [n]);
          return <Kid />;
        }
    """, "2", ["1", "0", "3"],
      "Children render whenever their parent does.",
      """Kid has no props, but when App renders again for n = 1, everything App returns renders too. Kid ran once
      at the start and once more."""),

    q("memo", """
        import { memo, useEffect, useState } from "react";
        let kid = 0;

        const Kid = memo(function Kid() {
          kid++;
          return null;
        });
        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => setN(1), []);
          useEffect(() => { if (n === 1) console.log(kid); }, [n]);
          return <Kid />;
        }
    """, "1", ["2", "0", "3"],
      "memo skips a render when every prop is the same.",
      """memo compares the new props with the old using Object.is. Kid has no props, so when App renders again
      Kid is skipped, and it rendered only once."""),

    q("stale-n", """
        import { useEffect, useState } from "react";

        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => {
            setN(5);
            console.log(n);
          }, []);
          return <p>{n}</p>;
        }
    """, "0", ["5", "undefined", "1"],
      "Setting state does not change the variable.",
      """setN(5) asks for a new render in which n will be 5. The effect's own n belongs to the first render and
      stays 0 for as long as that function runs."""),

    q("lazy-init", """
        import { useEffect, useState } from "react";
        let made = 0;

        export default function App() {
          const [n, setN] = useState(() => {
            made++;
            return 1;
          });
          useEffect(() => setN(2), []);
          useEffect(() => { if (n === 2) console.log(made); }, [n]);
          return <p>{n}</p>;
        }
    """, "1", ["2", "0", "3"],
      "The initialiser function runs on the first render only.",
      """A function given to useState makes the starting value, so React calls it once. On later renders it
      already has the state and never calls it again."""),

    q("ref-render", """
        import { useEffect, useRef } from "react";

        export default function App() {
          const seen = useRef(0);
          useEffect(() => {
            seen.current = 5;
          }, []);
          return <p>{seen.current}</p>;
        }
    """, "<p>0</p>", ["<p>5</p>", "<p></p>", "<p>undefined</p>"],
      "Changing a ref does not render again.",
      """useRef keeps a value between renders, but setting .current does not ask for a render. The ref holds 5
      and the page still shows what the only render saw."""),

    q("key-reset", """
        import { useEffect, useState } from "react";

        function Show({ start }) {
          const [v] = useState(start);
          return <b>{v}</b>;
        }
        export default function App() {
          const [s, setS] = useState(1);
          useEffect(() => setS(2), []);
          return <Show key={s} start={s} />;
        }
    """, "<b>2</b>", ["<b>1</b>", "<b>3</b>", "<b></b>"],
      "A new key makes a new component.",
      """When the key changes from 1 to 2, React throws the old Show away with its state and mounts a new one,
      whose useState starts from the new start prop: 2."""),

    q("initial-once", """
        import { useEffect, useState } from "react";

        function Show({ start }) {
          const [v] = useState(start);
          return <b>{v}</b>;
        }
        export default function App() {
          const [s, setS] = useState(1);
          useEffect(() => setS(2), []);
          return <Show start={s} />;
        }
    """, "<b>1</b>", ["<b>2</b>", "<b>3</b>", "<b></b>"],
      "useState reads its argument only on the first render.",
      """Show is the same component in the same place, so it keeps its state. The new start prop arrives, but
      useState(start) ignores it after the first render."""),

    q("cleanup-order", """
        import { useEffect, useState } from "react";
        const log = [];

        export default function App() {
          const [n, setN] = useState(0);
          useEffect(() => {
            log.push("on " + n);
            return () => log.push("off " + n);
          }, [n]);
          useEffect(() => setN(1), []);
          useEffect(() => { if (n === 1) console.log(log.join(", ")); }, [n]);
          return null;
        }
    """, "on 0, off 0, on 1", ["on 0, on 1, off 1", "on 0, off 1, on 1", "on 0, on 1"],
      "The old cleanup runs before the new effect, and sees the old n.",
      """When n changes React first runs the cleanup from the last render, which closed over n = 0, and only
      then the new effect with n = 1."""),
]
