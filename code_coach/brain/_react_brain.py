"""The React pack's templates: small React programs, every answer modelled by hand.

Each prompt is a whole React module whose `export default` is the component on the page (the React runner's
convention, code_coach/react/runner.py). What the question asks is read off the mounted page by a probe, chosen by the
activity (`PROBES` in pack_reactcore.py): the page's text, what was logged, whether App rendered a second time, or
whether it threw. tests/test_brain_packs.py runs every template through React 19 in a real browser
(`ReactOracleTests`) and holds these answers to it.

The "Render Again?" items keep their prompt free of logging: their `check` is the prompt with a `console.log("R")`
as App's first line, and the probe counts the R's.
"""

from __future__ import annotations

import random

from .items import Item

APP = "export default function App() {"
WORDS = ("tea", "milk", "jam", "rice", "corn", "plum", "kiwi", "fig", "nut", "oat")


def _w(rng: random.Random, k: int = 1):
    picked = rng.sample(WORDS, k)
    return picked[0] if k == 1 else picked


def _app(*body: str, head: tuple[str, ...] = ()) -> str:
    return "\n".join((*head, APP, *("  " + b for b in body), "}"))


def _imp(*names: str) -> str:
    return "import { " + ", ".join(names) + ' } from "react";'


# ── What Shows: the text on the page ─────────────────────────────────────

def _show(body: str, answer: str, why: str, *, setup: str = "", head: tuple[str, ...] = ()) -> Item:
    lines = ([setup] if setup else []) + [f"return <p>[{body}]</p>;"]
    return Item(_app(*lines, head=head), answer, why)


def t_and_number(rng):
    n = rng.choice([0, rng.randint(2, 9)])
    return _show("{n && \"new\"}", "[0]" if n == 0 else "[new]",
                 "0 && x is 0, and React shows a number as text." if n == 0 else
                 "A non-zero number is truthy, so && gives the string.", setup=f"const n = {n};")


def t_and_compare(rng):
    n = rng.choice([0, rng.randint(2, 9)])
    return _show("{n > 0 && \"new\"}", "[]" if n == 0 else "[new]",
                 "n > 0 is false, and React draws nothing for false." if n == 0 else
                 "n > 0 is true, so && gives the string.", setup=f"const n = {n};")


def t_ternary_empty(rng):
    w = rng.choice(["", _w(rng)])
    return _show("{s ? \"yes\" : \"no\"}", "[no]" if w == "" else "[yes]",
                 "An empty string is falsy." if w == "" else "A non-empty string is truthy.",
                 setup=f'const s = "{w}";')


def t_length_and(rng):
    xs = rng.choice([[], _w(rng, rng.randint(1, 2))])
    lit = "[" + ", ".join(f'"{x}"' for x in xs) + "]"
    ans = "[0]" if not xs else "[" + "".join(xs) + "]"
    return _show('{xs.length && xs.join("")}', ans,
                 "An empty list's length is 0, and 0 is shown." if not xs else
                 "The length is truthy, so the joined words are shown.", setup=f"const xs = {lit};")


def t_map_numbers(rng):
    a, b = rng.randint(2, 4), rng.randint(5, 9)
    return _show(f"{{[{a}, {b}].map((x) => x * 2)}}", f"[{2 * a}{2 * b}]",
                 "An array of numbers is drawn item after item, with nothing between them.")


def t_plain_nothing(rng):
    v = rng.choice(["null", "undefined", "false", "true"])
    return _show(f"{{{v}}}", "[]", f"React draws nothing for {v}.")


def t_string_of_bool(rng):
    v = rng.choice(["false", "true"])
    return _show(f"{{String({v})}}", f"[{v}]", "String() makes it text, and text is shown.")


def t_nullish_empty(rng):
    v = rng.choice(['""', "null"])
    return _show('{name ?? "guest"}', "[]" if v == '""' else "[guest]",
                 "?? only replaces null and undefined, and an empty string is shown as nothing." if v == '""' else
                 "name is null, so ?? gives the fallback.", setup=f"const name = {v};")


def t_or_empty(rng):
    v = rng.choice(['""', '"ann"'])
    return _show('{name || "guest"}', "[guest]" if v == '""' else "[ann]",
                 "|| replaces any falsy value, the empty string included." if v == '""' else
                 "A non-empty string is truthy, so || keeps it.", setup=f"const name = {v};")


def t_plus_string(rng):
    n = rng.randint(2, 9)
    return _show('{n + "1"}', f"[{n}1]", "Adding a string joins text: the number is turned into text first.",
                 setup=f"const n = {n};")


def t_adjacent(rng):
    a, b = rng.randint(1, 9), rng.randint(1, 9)
    return _show(f"{{{a}}}{{{b}}}", f"[{a}{b}]", "Two expressions side by side are drawn side by side, not added.")


def t_text_and_number(rng):
    n = rng.randint(2, 9)
    return _show("{n} items", f"[{n} items]", "The number, then the text after it, as written.", setup=f"const n = {n};")


def t_nan(rng):
    return _show('{NaN && "x"}', "[NaN]", "NaN is falsy, so && gives NaN, and NaN is a number React shows.")


def t_empty_array_truthy(rng):
    w = _w(rng)
    return _show(f'{{[] && "{w}"}}', f"[{w}]", "An empty array is truthy in JavaScript, so && gives the string.")


def t_empty_string_and(rng):
    return _show('{"" && "x"}', "[]", "&& gives the empty string, which shows as nothing.")


def t_component_null(rng):
    on = rng.choice(["true", "false"])
    head = ("function Hi({ on }) {", "  return on ? <b>hi</b> : null;", "}")
    return _show(f"<Hi on={{{on}}} />", "[hi]" if on == "true" else "[]",
                 "on is true, so Hi returns its <b>." if on == "true" else "A component that returns null draws nothing.",
                 head=head)


def t_nested_arrays(rng):
    a, b, c = rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    return _show(f"{{[{a}, [{b}, {c}]]}}", f"[{a}{b}{c}]", "Nested arrays are flattened: every item is drawn in order.")


def t_comparison(rng):
    a, b = rng.randint(1, 9), rng.randint(1, 9)
    return _show(f"{{{a} > {b}}}", "[]", "A comparison is a boolean, and React draws nothing for true or false.")


def t_indexes(rng):
    xs = _w(rng, rng.randint(2, 4))
    lit = "[" + ", ".join(f'"{x}"' for x in xs) + "]"
    return _show("{xs.map((x, i) => i)}", "[" + "".join(str(i) for i in range(len(xs))) + "]",
                 "map's second argument is the index, so it draws 0, 1, 2 ...", setup=f"const xs = {lit};")


def t_zero_or(rng):
    return _show('{0 || "none"}', "[none]", "0 is falsy, so || gives the fallback.")


SHOWS = [t_and_number, t_and_compare, t_ternary_empty, t_length_and, t_map_numbers, t_plain_nothing, t_string_of_bool,
         t_nullish_empty, t_or_empty, t_plus_string, t_adjacent, t_text_and_number, t_nan, t_empty_array_truthy,
         t_empty_string_and, t_component_null, t_nested_arrays, t_comparison, t_indexes, t_zero_or]


# ── Log Order: what is logged, in order, joined by spaces ────────────────

def l_render_effect_order(rng):
    a, k = rng.sample(["a", "b", "c", "d"], 2)
    return Item("\n".join((
        _imp("useEffect"),
        "function K() {",
        f'  useEffect(() => console.log("e{k}"));',
        f'  console.log("{k}");',
        "}",
        APP,
        f'  useEffect(() => console.log("e{a}"));',
        f'  console.log("{a}");',
        "  return <K />;",
        "}")), f"{a} {k} e{k} e{a}",
        "Renders go parent first; effects run after, child first.")


def l_batched(rng):
    k = rng.randint(2, 4)
    sets = " ".join(["setN(n + 1);"] * k)
    return Item(_app("const [n, setN] = useState(0);", f"useEffect(() => {{ {sets} }}, []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), "0 1",
                f"Each setN(n + 1) reads the same n, 0, so all {k} ask for 1: one more render.")


def l_updater(rng):
    k = rng.randint(2, 3)
    sets = " ".join(["setN((v) => v + 1);"] * k)
    return Item(_app("const [n, setN] = useState(0);", f"useEffect(() => {{ {sets} }}, []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), f"0 {k}",
                f"Updaters run one after the other on the latest value, and the {k} updates are one render.")


def l_same_value(rng):
    v = rng.randint(1, 9)
    return Item(_app(f"const [n, setN] = useState({v});", f"useEffect(() => setN({v}), []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), f"{v}",
                "Setting the value it already has does not render again.")


def l_effect_once(rng):
    return Item(_app("const [n, setN] = useState(0);", 'useEffect(() => console.log("e"), []);',
                     "useEffect(() => setN(1), []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), "0 e 1",
                "Render, then the effects; the second render does not run an effect with [] again.")


def l_effect_every(rng):
    return Item(_app("const [n, setN] = useState(0);", 'useEffect(() => console.log("e"));',
                     "useEffect(() => setN(1), []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), "0 e 1 e",
                "With no dependency list the effect runs after every render.")


def l_cleanup(rng):
    return Item("\n".join((
        _imp("useEffect", "useState"),
        APP,
        "  const [n, setN] = useState(1);",
        '  useEffect(() => { console.log(n); return () => console.log(-n); }, [n]);',
        "  useEffect(() => setN(2), []);",
        "}")), "1 -1 2",
        "When n changes, the old effect's cleanup (it logs -n) runs first, with the old n.")


def l_init_once(rng):
    return Item(_app('const [n, setN] = useState(() => { console.log("init"); return 0; });',
                     "useEffect(() => setN(5), []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), "init 0 5",
                "An initializer function runs on the first render only.")


def l_init_call(rng):
    return Item("\n".join((
        _imp("useEffect", "useState"),
        'function start() { console.log("init"); return 0; }',
        APP,
        "  const [n, setN] = useState(start());",
        "  useEffect(() => setN(5), []);",
        "  console.log(n);",
        "}")), "init 0 init 5",
        "start() is called on every render; React only ignores its result after the first.")


def l_layout_first(rng):
    return Item(_app('useEffect(() => console.log("effect"));', 'useLayoutEffect(() => console.log("layout"));',
                     'console.log("render");', head=(_imp("useEffect", "useLayoutEffect"),)),
                "render layout effect", "Layout effects run before ordinary effects, whatever the order written.")


def l_memo_once(rng):
    return Item(_app("const [n, setN] = useState(0);", 'useMemo(() => console.log("m"), []);',
                     "useEffect(() => setN(1), []);", "console.log(n);",
                     head=(_imp("useEffect", "useMemo", "useState"),)), "m 0 1",
                "useMemo with [] computes once; the second render reuses it.")


def l_ref_no_render(rng):
    return Item(_app("const r = useRef(0);", "useEffect(() => { r.current = 5; }, []);",
                     "console.log(r.current);", head=(_imp("useEffect", "useRef"),)), "0",
                "Changing a ref does not render again, so nothing logs the 5.")


def l_snapshot(rng):
    v = rng.randint(2, 9)
    return Item(_app("const [n, setN] = useState(0);",
                     f"useEffect(() => {{ setN({v}); console.log(\"in\", n); }}, []);", "console.log(n);",
                     head=(_imp("useEffect", "useState"),)), f"0 in 0 {v}",
                "Inside the effect n is still the value of its render, 0.")


LOGS = [l_render_effect_order, l_batched, l_updater, l_same_value, l_effect_once, l_effect_every, l_cleanup,
        l_init_once, l_init_call, l_layout_first, l_memo_once, l_ref_no_render, l_snapshot]


# ── Render Again?: does App render a second time? ────────────────────────

def _again(state_line: str, effect: str, answer: str, why: str, *, hooks=("useEffect", "useState")) -> Item:
    head = (_imp(*hooks),)
    prompt = _app(state_line, f"useEffect(() => {{ {effect} }}, []);", head=head)
    check = _app('console.log("R");', state_line, f"useEffect(() => {{ {effect} }}, []);", head=head)
    return Item(prompt, answer, why, check=check)


def a_same_number(rng):
    v = rng.randint(1, 9)
    return _again(f"const [n, setN] = useState({v});", f"setN({v});", "no",
                  "The value is the same as before (Object.is), so React skips the render.")


def a_new_number(rng):
    v = rng.randint(1, 9)
    return _again(f"const [n, setN] = useState({v});", "setN(n + 1);", "yes", "A different number is a change.")


def a_push(rng):
    w = _w(rng)
    return _again("const [xs, setXs] = useState([]);", f'xs.push("{w}"); setXs(xs);', "no",
                  "push changed the same array, and setting the same array is no change to React.")


def a_new_array(rng):
    w = _w(rng)
    return _again("const [xs, setXs] = useState([]);", f'setXs([...xs, "{w}"]);', "yes",
                  "A new array is a different value, so React renders.")


def a_mutate_object(rng):
    v = rng.randint(1, 9)
    return _again("const [o, setO] = useState({ n: 0 });", f"o.n = {v}; setO(o);", "no",
                  "The same object, changed inside: React compares the object, not its contents.")


def a_copy_object(rng):
    return _again("const [o, setO] = useState({ n: 0 });", "setO({ ...o });", "yes",
                  "A copy is a new object, even with the same contents.")


def a_ref(rng):
    v = rng.randint(1, 9)
    return _again("const r = useRef(0);", f"r.current = {v};", "no", "A ref can change without a render.",
                  hooks=("useEffect", "useRef"))


def a_same_bool(rng):
    return _again("const [on, setOn] = useState(true);", "setOn(true);", "no", "true to true is no change.")


def a_flip(rng):
    return _again("const [on, setOn] = useState(true);", "setOn(!on);", "yes", "!on is false: a change.")


def a_new_empty(rng):
    return _again("const [xs, setXs] = useState([]);", "setXs([]);", "yes",
                  "[] is a new array each time it is written, so it is not the same value.")


def a_same_string(rng):
    w = _w(rng)
    return _again(f'const [s, setS] = useState("{w}");', f'setS("{w}");', "no", "Equal strings are the same value.")


def a_nan(rng):
    return _again("const [n, setN] = useState(NaN);", "setN(NaN);", "no",
                  "React compares with Object.is, and Object.is(NaN, NaN) is true.")


def a_reducer_same(rng):
    prompt, answer, why, check = _reducer(
        "s", "yes", "Unlike a plain setter, a dispatch is not skipped up front: React calls App to run the reducer, "
                    "finds the same state and throws that render away, so the page does not change.")
    return Item(prompt, answer, why, check=check)


def a_reducer_new(rng):
    prompt, answer, why, check = _reducer("s + 1", "yes", "The reducer returned a new number.")
    return Item(prompt, answer, why, check=check)


def _reducer(result: str, answer: str, why: str) -> tuple[str, str, str, str]:
    head = (_imp("useEffect", "useReducer"),)
    lines = (f"const [s, go] = useReducer((s) => {result}, 0);", "useEffect(() => { go(); }, []);")
    return (_app(*lines, head=head), answer, why, _app('console.log("R");', *lines, head=head))


def a_effect_no_set(rng):
    return _again("const [n, setN] = useState(0);", "console.log(n);", "no",
                  "The effect only reads state; nothing asks for a render.")


AGAIN = [a_same_number, a_new_number, a_push, a_new_array, a_mutate_object, a_copy_object, a_ref, a_same_bool, a_flip,
         a_new_empty, a_same_string, a_nan, a_reducer_same, a_reducer_new, a_effect_no_set]


# ── Will It Render?: does it render, or throw? ─────────────────────────────

def _fe(lines: tuple[str, ...], answer: str, why: str, head: tuple[str, ...] = ()) -> Item:
    return Item(_app(*lines, head=head), answer, why)


def e_object_child(rng):
    return _fe(('const user = { name: "Ann" };', "return <p>{user}</p>;"), "error",
               "A plain object is not something React can draw.")


def e_object_field(rng):
    return _fe(('const user = { name: "Ann" };', "return <p>{user.name}</p>;"), "fine", "A string is fine to draw.")


def e_array_child(rng):
    return _fe(('return <p>{["a", "b"]}</p>;',), "fine", "An array of strings is drawn item by item.")


def e_date_child(rng):
    return _fe(("return <p>{new Date(0)}</p>;",), "error", "A Date is an object, not text: React refuses it.")


def e_undefined_component(rng):
    return _fe(("return <Missing />;",), "error", "Missing is undefined, so the element type is invalid.",
               head=("const Missing = undefined;",))


def e_lowercase_tag(rng):
    return _fe(("return <box>hi</box>;",), "fine", "A lowercase tag is an HTML element, even an unknown one.")


def e_return_undefined(rng):
    return _fe(("const x = 1;",), "fine", "Since React 18, returning undefined draws nothing.")


def e_set_in_render(rng):
    return _fe(("const [n, setN] = useState(0);", "setN(n + 1);", "return <p>{n}</p>;"), "error",
               "Setting state while rendering renders again, forever: React stops it with an error.",
               head=(_imp("useState"),))


def e_map_undefined(rng):
    return _fe(("const items = undefined;", "return <ul>{items.map((x) => <li>{x}</li>)}</ul>;"), "error",
               "Reading .map of undefined is a TypeError.")


def e_optional_map(rng):
    return _fe(("const items = undefined;", "return <ul>{items?.map((x) => <li>{x}</li>)}</ul>;"), "fine",
               "?. stops at undefined, and undefined draws nothing.")


def e_context_default(rng):
    return _fe(("return <p>{useContext(Theme)}</p>;",), "fine", "With no provider, a context gives its default.",
               head=(_imp("createContext", "useContext"), 'const Theme = createContext("light");'))


def e_ref_in_render(rng):
    return _fe(("const box = useRef(null);", "return <p ref={box}>{box.current.id}</p>;"), "error",
               "During the first render the ref is still null.", head=(_imp("useRef"),))


def e_bad_json(rng):
    return _fe(('const data = JSON.parse("{bad");', "return <p>{data}</p>;"), "error", "JSON.parse throws a SyntaxError.")


def e_style_string(rng):
    return _fe(('return <p style="color: red">hi</p>;',), "error",
               "style must be an object like {{ color: \"red\" }}; React throws on a string.")


def e_style_object(rng):
    return _fe(('return <p style={{ color: "red" }}>hi</p>;',), "fine", "style takes an object of properties.")


def e_class_attr(rng):
    return _fe(('return <p class="big">hi</p>;',), "fine", "React warns and asks for className, but it still renders.")


def e_two_roots(rng):
    return _fe(("return <p>a</p><p>b</p>;",), "error", "Two elements side by side need a wrapper: it does not compile.")


def e_fragment(rng):
    return _fe(("return <><p>a</p><p>b</p></>;",), "fine", "A fragment <>...</> wraps them without an element.")


ERRORS = [e_object_child, e_object_field, e_array_child, e_date_child, e_undefined_component, e_lowercase_tag,
          e_return_undefined, e_set_in_render, e_map_undefined, e_optional_map, e_context_default, e_ref_in_render,
          e_bad_json, e_style_string, e_style_object, e_class_attr, e_two_roots, e_fragment]
