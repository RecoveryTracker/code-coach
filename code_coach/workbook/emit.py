"""Reference solutions, built per language from a small set of shapes.

An exercise says what the program must print and nothing about how, because
that part is the same question in every language. The answer is not: printing
a number is one line in Python and four in C.

So an exercise carries a *shape* — "loop from a to b printing this" — and each
language knows how to write each shape. Ten shapes, seven languages, and
every exercise on a page is the same shape with different numbers. That is
what makes a page of them cheap to write and repetitive to work through,
which is the whole point of a workbook page.

The shapes are deliberately few. An eleventh shape is a new thing to learn; a
hundredth exercise in an existing shape is practice.

Expressions are passed through as text (`i * 2`, `i % 3 == 0`). Infix
arithmetic and comparison happen to be spelled identically in all seven, so
the exercise can hold the expression and stay language-agnostic. Anything
where they differ — integer division, string building — belongs in a shape
rather than in an expression.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

# Languages the workbook runs in. SQL is left out on purpose: it has no
# statement that prints a line and no loop, so every shape here would have to
# be faked, and a faked exercise teaches the fake.
# The languages the workbook is offered in. A name is here only when this
# machine can run it, because every page is checked by executing its
# reference answer — see emit_newlang.RUNNABLE for the four that were added
# with their toolchains, and UNVERIFIED for the twelve written but dark.
LANGUAGES: tuple[str, ...] = (
    "python",
    "javascript",
    "typescript",
    "dart",
    "c",
    "cpp",
    "rust",
    "go",
    "php",
    "lua",
    "zig",
    "ruby",
    "java",
    "csharp",
    "odin",
    "lisp",
    "swift",
    "kotlin",
)

NL = "\n"


@dataclass(frozen=True)
class Shape:
    """One program skeleton, named, with the arguments it takes."""

    id: str
    # What the student is being asked to do, for the page header.
    teaches: str


SHAPES: tuple[Shape, ...] = (
    Shape("print_text", "putting a line of text on the screen"),
    Shape("print_expr", "evaluating an expression and printing the result"),
    Shape("let_print", "holding a value in a variable, then printing it"),
    Shape("let2_print", "combining two variables into a result"),
    Shape("for_print", "a loop that runs a fixed number of times"),
    Shape("for_range_print", "a loop over a range you choose"),
    Shape("for_sum", "carrying a running total through a loop"),
    Shape("for_if_print", "a decision inside a loop"),
    Shape("for_down", "a loop that counts backwards"),
    Shape("for_nested", "a loop inside a loop"),
)

SHAPE_IDS: tuple[str, ...] = tuple(s.id for s in SHAPES)


def _q(text: str) -> str:
    """A double-quoted literal, safe for every language here."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _lines(*parts: str) -> str:
    return NL.join(parts)


# ── Python ───────────────────────────────────────────────────

def _python(shape: str, a: dict) -> str:
    if shape == "print_text":
        return f"print({_q(a['text'])})"
    if shape == "print_expr":
        return f"print({a['expr']})"
    if shape == "let_print":
        return _lines(f"{a['name']} = {a['value']}", f"print({a['expr']})")
    if shape == "let2_print":
        return _lines(
            f"{a['name1']} = {a['value1']}",
            f"{a['name2']} = {a['value2']}",
            f"print({a['expr']})",
        )
    if shape == "for_print":
        return _lines(
            f"for i in range({a['count']}):", f"    print({a['expr']})"
        )
    if shape == "for_range_print":
        return _lines(
            f"for i in range({a['lo']}, {a['hi']} + 1):",
            f"    print({a['expr']})",
        )
    if shape == "for_sum":
        return _lines(
            "total = 0",
            f"for i in range({a['lo']}, {a['hi']} + 1):",
            f"    total += {a['expr']}",
            "print(total)",
        )
    if shape == "for_if_print":
        return _lines(
            f"for i in range({a['lo']}, {a['hi']} + 1):",
            f"    if {a['cond']}:",
            f"        print({a['expr']})",
        )
    if shape == "for_down":
        return _lines(
            f"for i in range({a['hi']}, {a['lo']} - 1, -1):",
            f"    print({a['expr']})",
        )
    if shape == "for_nested":
        return _lines(
            f"for i in range(1, {a['rows']} + 1):",
            f"    for j in range(1, {a['cols']} + 1):",
            f"        print({a['expr']})",
        )
    raise KeyError(shape)


# ── JavaScript and TypeScript ────────────────────────────────

def _js(shape: str, a: dict) -> str:
    if shape == "print_text":
        return f"console.log({_q(a['text'])});"
    if shape == "print_expr":
        return f"console.log({a['expr']});"
    if shape == "let_print":
        return _lines(
            f"const {a['name']} = {a['value']};", f"console.log({a['expr']});"
        )
    if shape == "let2_print":
        return _lines(
            f"const {a['name1']} = {a['value1']};",
            f"const {a['name2']} = {a['value2']};",
            f"console.log({a['expr']});",
        )
    if shape == "for_print":
        return _lines(
            f"for (let i = 0; i < {a['count']}; i++) {{",
            f"  console.log({a['expr']});",
            "}",
        )
    if shape == "for_range_print":
        return _lines(
            f"for (let i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"  console.log({a['expr']});",
            "}",
        )
    if shape == "for_sum":
        return _lines(
            "let total = 0;",
            f"for (let i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"  total += {a['expr']};",
            "}",
            "console.log(total);",
        )
    if shape == "for_if_print":
        return _lines(
            f"for (let i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"  if ({a['cond']}) {{",
            f"    console.log({a['expr']});",
            "  }",
            "}",
        )
    if shape == "for_down":
        return _lines(
            f"for (let i = {a['hi']}; i >= {a['lo']}; i--) {{",
            f"  console.log({a['expr']});",
            "}",
        )
    if shape == "for_nested":
        return _lines(
            f"for (let i = 1; i <= {a['rows']}; i++) {{",
            f"  for (let j = 1; j <= {a['cols']}; j++) {{",
            f"    console.log({a['expr']});",
            "  }",
            "}",
        )
    raise KeyError(shape)


# ── Dart ─────────────────────────────────────────────────────

def _dart_body(shape: str, a: dict) -> str:
    if shape == "print_text":
        return f"print({_q(a['text'])});"
    if shape == "print_expr":
        return f"print({a['expr']});"
    if shape == "let_print":
        return _lines(
            f"var {a['name']} = {a['value']};", f"  print({a['expr']});"
        )
    if shape == "let2_print":
        return _lines(
            f"var {a['name1']} = {a['value1']};",
            f"  var {a['name2']} = {a['value2']};",
            f"  print({a['expr']});",
        )
    if shape == "for_print":
        return _lines(
            f"for (var i = 0; i < {a['count']}; i++) {{",
            f"    print({a['expr']});",
            "  }",
        )
    if shape == "for_range_print":
        return _lines(
            f"for (var i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    print({a['expr']});",
            "  }",
        )
    if shape == "for_sum":
        return _lines(
            "var total = 0;",
            f"  for (var i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    total += {a['expr']};",
            "  }",
            "  print(total);",
        )
    if shape == "for_if_print":
        return _lines(
            f"for (var i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    if ({a['cond']}) {{",
            f"      print({a['expr']});",
            "    }",
            "  }",
        )
    if shape == "for_down":
        return _lines(
            f"for (var i = {a['hi']}; i >= {a['lo']}; i--) {{",
            f"    print({a['expr']});",
            "  }",
        )
    if shape == "for_nested":
        return _lines(
            f"for (var i = 1; i <= {a['rows']}; i++) {{",
            f"    for (var j = 1; j <= {a['cols']}; j++) {{",
            f"      print({a['expr']});",
            "    }",
            "  }",
        )
    raise KeyError(shape)


def _dart(shape: str, a: dict) -> str:
    return "void main() {" + NL + "  " + _dart_body(shape, a) + NL + "}"


# ── C ────────────────────────────────────────────────────────

def _printf(expr: str) -> str:
    return 'printf("%d\\n", ' + expr + ");"


def _c_body(shape: str, a: dict) -> str:
    if shape == "print_text":
        return 'printf("%s\\n", ' + _q(a["text"]) + ");"
    if shape == "print_expr":
        return _printf(a["expr"])
    if shape == "let_print":
        return _lines(
            f"int {a['name']} = {a['value']};", "  " + _printf(a["expr"])
        )
    if shape == "let2_print":
        return _lines(
            f"int {a['name1']} = {a['value1']};",
            f"  int {a['name2']} = {a['value2']};",
            "  " + _printf(a["expr"]),
        )
    if shape == "for_print":
        return _lines(
            f"for (int i = 0; i < {a['count']}; i++) {{",
            "    " + _printf(a["expr"]),
            "  }",
        )
    if shape == "for_range_print":
        return _lines(
            f"for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            "    " + _printf(a["expr"]),
            "  }",
        )
    if shape == "for_sum":
        return _lines(
            "int total = 0;",
            f"  for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    total += {a['expr']};",
            "  }",
            "  " + _printf("total"),
        )
    if shape == "for_if_print":
        return _lines(
            f"for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    if ({a['cond']}) {{",
            "      " + _printf(a["expr"]),
            "    }",
            "  }",
        )
    if shape == "for_down":
        return _lines(
            f"for (int i = {a['hi']}; i >= {a['lo']}; i--) {{",
            "    " + _printf(a["expr"]),
            "  }",
        )
    if shape == "for_nested":
        return _lines(
            f"for (int i = 1; i <= {a['rows']}; i++) {{",
            f"    for (int j = 1; j <= {a['cols']}; j++) {{",
            "      " + _printf(a["expr"]),
            "    }",
            "  }",
        )
    raise KeyError(shape)


def _c(shape: str, a: dict) -> str:
    return (
        "#include <stdio.h>"
        + NL
        + NL
        + "int main(void) {"
        + NL
        + "  "
        + _c_body(shape, a)
        + NL
        + "  return 0;"
        + NL
        + "}"
    )


# ── C++ ──────────────────────────────────────────────────────

def _cout(expr: str) -> str:
    return "std::cout << " + expr + ' << "\\n";'


def _cpp_body(shape: str, a: dict) -> str:
    if shape == "print_text":
        return _cout(_q(a["text"]))
    if shape == "print_expr":
        return _cout(a["expr"])
    if shape == "let_print":
        return _lines(
            f"int {a['name']} = {a['value']};", "  " + _cout(a["expr"])
        )
    if shape == "let2_print":
        return _lines(
            f"int {a['name1']} = {a['value1']};",
            f"  int {a['name2']} = {a['value2']};",
            "  " + _cout(a["expr"]),
        )
    if shape == "for_print":
        return _lines(
            f"for (int i = 0; i < {a['count']}; i++) {{",
            "    " + _cout(a["expr"]),
            "  }",
        )
    if shape == "for_range_print":
        return _lines(
            f"for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            "    " + _cout(a["expr"]),
            "  }",
        )
    if shape == "for_sum":
        return _lines(
            "int total = 0;",
            f"  for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    total += {a['expr']};",
            "  }",
            "  " + _cout("total"),
        )
    if shape == "for_if_print":
        return _lines(
            f"for (int i = {a['lo']}; i <= {a['hi']}; i++) {{",
            f"    if ({a['cond']}) {{",
            "      " + _cout(a["expr"]),
            "    }",
            "  }",
        )
    if shape == "for_down":
        return _lines(
            f"for (int i = {a['hi']}; i >= {a['lo']}; i--) {{",
            "    " + _cout(a["expr"]),
            "  }",
        )
    if shape == "for_nested":
        return _lines(
            f"for (int i = 1; i <= {a['rows']}; i++) {{",
            f"    for (int j = 1; j <= {a['cols']}; j++) {{",
            "      " + _cout(a["expr"]),
            "    }",
            "  }",
        )
    raise KeyError(shape)


def _cpp(shape: str, a: dict) -> str:
    return (
        "#include <iostream>"
        + NL
        + NL
        + "int main() {"
        + NL
        + "  "
        + _cpp_body(shape, a)
        + NL
        + "  return 0;"
        + NL
        + "}"
    )


# ── Rust ─────────────────────────────────────────────────────

def _println(expr: str) -> str:
    return 'println!("{}", ' + expr + ");"


def _rust_body(shape: str, a: dict) -> str:
    if shape == "print_text":
        return _println(_q(a["text"]))
    if shape == "print_expr":
        return _println(a["expr"])
    if shape == "let_print":
        return _lines(
            f"let {a['name']} = {a['value']};", "    " + _println(a["expr"])
        )
    if shape == "let2_print":
        return _lines(
            f"let {a['name1']} = {a['value1']};",
            f"    let {a['name2']} = {a['value2']};",
            "    " + _println(a["expr"]),
        )
    if shape == "for_print":
        return _lines(
            f"for i in 0..{a['count']} {{",
            "        " + _println(a["expr"]),
            "    }",
        )
    if shape == "for_range_print":
        return _lines(
            f"for i in {a['lo']}..={a['hi']} {{",
            "        " + _println(a["expr"]),
            "    }",
        )
    if shape == "for_sum":
        return _lines(
            "let mut total = 0;",
            f"    for i in {a['lo']}..={a['hi']} {{",
            f"        total += {a['expr']};",
            "    }",
            "    " + _println("total"),
        )
    if shape == "for_if_print":
        return _lines(
            f"for i in {a['lo']}..={a['hi']} {{",
            f"        if {a['cond']} {{",
            "            " + _println(a["expr"]),
            "        }",
            "    }",
        )
    if shape == "for_down":
        return _lines(
            f"for i in ({a['lo']}..={a['hi']}).rev() {{",
            "        " + _println(a["expr"]),
            "    }",
        )
    if shape == "for_nested":
        return _lines(
            f"for i in 1..={a['rows']} {{",
            f"        for j in 1..={a['cols']} {{",
            "            " + _println(a["expr"]),
            "        }",
            "    }",
        )
    raise KeyError(shape)


def _rust(shape: str, a: dict) -> str:
    return "fn main() {" + NL + "    " + _rust_body(shape, a) + NL + "}"


_EMITTERS: dict[str, Callable[[str, dict], str]] = {
    "python": _python,
    "javascript": _js,
    "typescript": _js,
    "dart": _dart,
    "c": _c,
    "cpp": _cpp,
    "rust": _rust,
}


def solution(language: str, shape: str, args: dict) -> str | None:
    """The reference program for one exercise, or None when this language
    does not have one.

    The later shapes live in `emit_more` and only exist in three languages;
    everything asks here regardless, so nothing else has to know where a
    given shape is written.
    """
    from code_coach.workbook import (
        emit_more,
        emit_more2,
        emit_more3,
        emit_more4,
        emit_python,
        emit_python2,
        emit_python3,
        emit_python4,
        emit_python5,
        emit_python6,
        emit_python7,
        emit_python8,
        emit_python9,
        emit_python10,
        emit_python11,
        emit_python12,
        emit_python13,
        emit_python14,
        emit_python15,
        emit_python16,
        emit_python17,
        emit_python18,
        emit_python19,
        emit_python20,
        emit_python21,
        emit_js,
        emit_js2,
        emit_js3,
        emit_js4,
        emit_js5,
        emit_js6,
        emit_js7,
        emit_js8,
        emit_ts,
        emit_ts2,
        emit_ts3,
        emit_ts4,
        emit_ts5,
        emit_ts6,
        emit_algo,
        emit_algo2,
        emit_algo3,
        emit_pg,
        emit_sql,
        emit_algo4,
        emit_nodes,
        emit_graph,
        emit_c,
        emit_rust,
        emit_ts7,
        emit_js9,
        emit_dart2,
        emit_cpp2,
        emit_sql2,
        emit_sql3,
        emit_webnodes,
        emit_newlang,
        emit_newlang2,
        emit_newlang3,
        emit_newlang4,
        emit_newlang5,
        emit_topup,
        emit_rust3,
        emit_js10,
        emit_js11,
        emit_jsgame,
        emit_jsbuild,
        emit_jsasync,
        emit_jsplanets,
        emit_jslifting,
        emit_jsnode,
        emit_jsmusic,
        emit_jscooking,
        emit_jsreact,
        emit_pyscript,
        emit_pyweb,
        emit_pydata,
        emit_pyml,
        emit_bash,
    )

    if emit_bash.handles(shape):
        return emit_bash.solution(language, shape, args)
    if emit_pg.handles(shape):
        return emit_pg.solution(language, shape, args)
    if emit_dart2.handles(shape):
        return emit_dart2.solution(language, shape, args)
    if emit_newlang.handles(shape) and language in emit_newlang.RUNNABLE:
        return emit_newlang.solution(language, shape, args)
    if emit_newlang2.handles(shape) and language in emit_newlang.RUNNABLE:
        return emit_newlang2.solution(language, shape, args)
    if emit_newlang3.handles(shape) and language in emit_newlang.RUNNABLE:
        return emit_newlang3.solution(language, shape, args)
    # Its own gate rather than RUNNABLE: two of these pages ask for a
    # position in a list, and the language that counts from one answers
    # them differently, so it is given no reference and loses the page.
    if emit_newlang4.handles(shape) and emit_newlang4.supports(language, shape):
        return emit_newlang4.solution(language, shape, args)
    if emit_newlang5.handles(shape) and emit_newlang5.supports(language, shape):
        return emit_newlang5.solution(language, shape, args)
    if emit_webnodes.handles(shape):
        return emit_webnodes.solution(language, shape, args)
    if emit_js10.handles(shape):
        return emit_js10.solution(language, shape, args)
    if emit_js11.handles(shape):
        return emit_js11.solution(language, shape, args)
    if emit_jsgame.handles(shape):
        return emit_jsgame.solution(language, shape, args)
    if emit_jsbuild.handles(shape):
        return emit_jsbuild.solution(language, shape, args)
    if emit_jsasync.handles(shape):
        return emit_jsasync.solution(language, shape, args)
    if emit_jsplanets.handles(shape):
        return emit_jsplanets.solution(language, shape, args)
    if emit_jslifting.handles(shape):
        return emit_jslifting.solution(language, shape, args)
    if emit_jsnode.handles(shape):
        return emit_jsnode.solution(language, shape, args)
    if emit_jsmusic.handles(shape):
        return emit_jsmusic.solution(language, shape, args)
    if emit_jscooking.handles(shape):
        return emit_jscooking.solution(language, shape, args)
    if emit_jsreact.handles(shape):
        return emit_jsreact.solution(language, shape, args)
    if emit_pyscript.handles(shape):
        return emit_pyscript.solution(language, shape, args)
    if emit_pyweb.handles(shape):
        return emit_pyweb.solution(language, shape, args)
    if emit_pydata.handles(shape):
        return emit_pydata.solution(language, shape, args)
    if emit_pyml.handles(shape):
        return emit_pyml.solution(language, shape, args)
    if emit_rust3.handles(shape):
        return emit_rust3.solution(language, shape, args)
    if emit_topup.handles(shape):
        return emit_topup.solution(language, shape, args)
    if emit_sql3.handles(shape):
        return emit_sql3.solution(language, shape, args)
    if emit_sql2.handles(shape):
        return emit_sql2.solution(language, shape, args)
    if emit_cpp2.handles(shape):
        return emit_cpp2.solution(language, shape, args)
    if emit_js9.handles(shape):
        return emit_js9.solution(language, shape, args)
    if emit_ts7.handles(shape):
        return emit_ts7.solution(language, shape, args)
    if emit_rust.handles(shape):
        return emit_rust.solution(language, shape, args)
    if emit_c.handles(shape):
        return emit_c.solution(language, shape, args)
    if emit_graph.handles(shape):
        return emit_graph.solution(language, shape, args)
    if emit_nodes.handles(shape):
        return emit_nodes.solution(language, shape, args)
    if emit_algo4.handles(shape):
        return emit_algo4.solution(language, shape, args)
    if emit_sql.handles(shape):
        return emit_sql.solution(language, shape, args)
    if emit_algo3.handles(shape):
        return emit_algo3.solution(language, shape, args)
    if emit_algo2.handles(shape):
        return emit_algo2.solution(language, shape, args)
    if emit_algo.handles(shape):
        return emit_algo.solution(language, shape, args)
    if emit_ts6.handles(shape):
        return emit_ts6.solution(language, shape, args)
    if emit_ts5.handles(shape):
        return emit_ts5.solution(language, shape, args)
    if emit_ts4.handles(shape):
        return emit_ts4.solution(language, shape, args)
    if emit_ts3.handles(shape):
        return emit_ts3.solution(language, shape, args)
    if emit_ts2.handles(shape):
        return emit_ts2.solution(language, shape, args)
    if emit_ts.handles(shape):
        return emit_ts.solution(language, shape, args)
    if emit_js8.handles(shape):
        return emit_js8.solution(language, shape, args)
    if emit_js7.handles(shape):
        return emit_js7.solution(language, shape, args)
    if emit_js6.handles(shape):
        return emit_js6.solution(language, shape, args)
    if emit_js5.handles(shape):
        return emit_js5.solution(language, shape, args)
    if emit_js4.handles(shape):
        return emit_js4.solution(language, shape, args)
    if emit_js3.handles(shape):
        return emit_js3.solution(language, shape, args)
    if emit_js2.handles(shape):
        return emit_js2.solution(language, shape, args)
    if emit_js.handles(shape):
        return emit_js.solution(language, shape, args)
    if emit_python21.handles(shape):
        return emit_python21.solution(language, shape, args)
    if emit_python20.handles(shape):
        return emit_python20.solution(language, shape, args)
    if emit_python19.handles(shape):
        return emit_python19.solution(language, shape, args)
    if emit_python18.handles(shape):
        return emit_python18.solution(language, shape, args)
    if emit_python17.handles(shape):
        return emit_python17.solution(language, shape, args)
    if emit_python16.handles(shape):
        return emit_python16.solution(language, shape, args)
    if emit_python15.handles(shape):
        return emit_python15.solution(language, shape, args)
    if emit_python14.handles(shape):
        return emit_python14.solution(language, shape, args)
    if emit_python13.handles(shape):
        return emit_python13.solution(language, shape, args)
    if emit_python12.handles(shape):
        return emit_python12.solution(language, shape, args)
    if emit_python11.handles(shape):
        return emit_python11.solution(language, shape, args)
    if emit_python10.handles(shape):
        return emit_python10.solution(language, shape, args)
    if emit_python9.handles(shape):
        return emit_python9.solution(language, shape, args)
    if emit_python8.handles(shape):
        return emit_python8.solution(language, shape, args)
    if emit_python7.handles(shape):
        return emit_python7.solution(language, shape, args)
    if emit_python6.handles(shape):
        return emit_python6.solution(language, shape, args)
    if emit_python5.handles(shape):
        return emit_python5.solution(language, shape, args)
    if emit_python4.handles(shape):
        return emit_python4.solution(language, shape, args)
    if emit_python3.handles(shape):
        return emit_python3.solution(language, shape, args)
    if emit_python2.handles(shape):
        return emit_python2.solution(language, shape, args)
    if emit_python.handles(shape):
        return emit_python.solution(language, shape, args)
    if emit_more4.handles(shape):
        return emit_more4.solution(language, shape, args)
    if emit_more3.handles(shape):
        return emit_more3.solution(language, shape, args)
    if emit_more2.handles(shape):
        return emit_more2.solution(language, shape, args)
    if emit_more.handles(shape):
        return emit_more.solution(language, shape, args)
    emit = _EMITTERS.get(language)
    if emit is None:
        return None
    return emit(shape, args)


def supports(language: str) -> bool:
    """Whether the workbook runs in this language at all.

    SQL is not in _EMITTERS because it shares no shapes with the others —
    it does not print, so none of the printing shapes can be written in it.
    Its pages come from emit_sql, which is asked before that table.
    PostgreSQL is the same case again, with its own pages for the places
    it differs from SQLite.

    The four newest languages are the same case for the opposite reason:
    they share exactly one shape and none of the rest, so they have their
    own emitter and would otherwise be reported as unsupported while
    happily answering the page they do have.

    The two database dialects are asked for their own LANGUAGES rather
    than named here. This was `language == "sql"` until PostgreSQL
    arrived and quietly had no workbook despite having seven pages of
    one — a second literal would have been a second thing to remember,
    and there will be a third dialect one day.
    """
    from code_coach.workbook import emit_bash, emit_newlang, emit_pg, emit_sql

    return (
        language in _EMITTERS
        or language in emit_sql.LANGUAGES
        or language in emit_pg.LANGUAGES
        or language in emit_bash.LANGUAGES
        or language in emit_newlang.RUNNABLE
    )


def all_shape_ids() -> tuple[str, ...]:
    from code_coach.workbook import (
        emit_more,
        emit_more2,
        emit_more3,
        emit_more4,
        emit_python,
        emit_python2,
        emit_python3,
        emit_python4,
        emit_python5,
        emit_python6,
        emit_python7,
        emit_python8,
        emit_python9,
        emit_python10,
        emit_python11,
        emit_python12,
        emit_python13,
        emit_python14,
        emit_python15,
        emit_python16,
        emit_python17,
        emit_python18,
        emit_python19,
        emit_python20,
        emit_python21,
        emit_js,
        emit_js2,
        emit_js3,
        emit_js4,
        emit_js5,
        emit_js6,
        emit_js7,
        emit_js8,
        emit_ts,
        emit_ts2,
        emit_ts3,
        emit_ts4,
        emit_ts5,
        emit_ts6,
        emit_algo,
        emit_algo2,
        emit_algo3,
        emit_sql,
        emit_algo4,
        emit_nodes,
        emit_graph,
        emit_c,
        emit_rust,
        emit_ts7,
        emit_js9,
        emit_dart2,
        emit_cpp2,
        emit_pg,
        emit_sql2,
        emit_sql3,
        emit_webnodes,
        emit_topup,
        emit_rust3,
        emit_js10,
        emit_js11,
        emit_jsgame,
        emit_jsbuild,
        emit_jsasync,
        emit_jsplanets,
        emit_jslifting,
        emit_jsnode,
        emit_jsmusic,
        emit_jscooking,
        emit_jsreact,
        emit_pyscript,
        emit_pyweb,
        emit_pydata,
        emit_pyml,
        emit_bash,
    )

    return (
        SHAPE_IDS
        + emit_more.SHAPE_IDS
        + emit_more2.SHAPE_IDS
        + emit_more3.SHAPE_IDS
        + emit_more4.SHAPE_IDS
        + emit_python.SHAPE_IDS
        + emit_python2.SHAPE_IDS
        + emit_python3.SHAPE_IDS
        + emit_python4.SHAPE_IDS
        + emit_python5.SHAPE_IDS
        + emit_python6.SHAPE_IDS
        + emit_python7.SHAPE_IDS
        + emit_python8.SHAPE_IDS
        + emit_python9.SHAPE_IDS
        + emit_python10.SHAPE_IDS
        + emit_python11.SHAPE_IDS
        + emit_python12.SHAPE_IDS
        + emit_python13.SHAPE_IDS
        + emit_python14.SHAPE_IDS
        + emit_python15.SHAPE_IDS
        + emit_python16.SHAPE_IDS
        + emit_python17.SHAPE_IDS
        + emit_python18.SHAPE_IDS
        + emit_python19.SHAPE_IDS
        + emit_python20.SHAPE_IDS
        + emit_python21.SHAPE_IDS
        + emit_js.SHAPE_IDS
        + emit_js2.SHAPE_IDS
        + emit_js3.SHAPE_IDS
        + emit_js4.SHAPE_IDS
        + emit_js5.SHAPE_IDS
        + emit_js6.SHAPE_IDS
        + emit_js7.SHAPE_IDS
        + emit_js8.SHAPE_IDS
        + emit_ts.SHAPE_IDS
        + emit_ts2.SHAPE_IDS
        + emit_ts3.SHAPE_IDS
        + emit_ts4.SHAPE_IDS
        + emit_ts5.SHAPE_IDS
        + emit_ts6.SHAPE_IDS
        + emit_algo.SHAPE_IDS
        + emit_algo2.SHAPE_IDS
        + emit_algo3.SHAPE_IDS
        + emit_sql.SHAPE_IDS
        + emit_algo4.SHAPE_IDS
        + emit_nodes.SHAPE_IDS
        + emit_graph.SHAPE_IDS
        + emit_c.SHAPE_IDS
        + emit_rust.SHAPE_IDS
        + emit_ts7.SHAPE_IDS
        + emit_js9.SHAPE_IDS
        + emit_dart2.SHAPE_IDS
        + emit_cpp2.SHAPE_IDS
        + emit_sql2.SHAPE_IDS
        + emit_pg.SHAPE_IDS
        + emit_sql3.SHAPE_IDS
        + emit_webnodes.SHAPE_IDS
        + emit_topup.SHAPE_IDS
        + emit_rust3.SHAPE_IDS
        + emit_js10.SHAPE_IDS
        + emit_js11.SHAPE_IDS
        + emit_jsgame.SHAPE_IDS
        + emit_jsbuild.SHAPE_IDS
        + emit_jsasync.SHAPE_IDS
        + emit_jsplanets.SHAPE_IDS
        + emit_jslifting.SHAPE_IDS
        + emit_jsnode.SHAPE_IDS
        + emit_jsmusic.SHAPE_IDS
        + emit_jscooking.SHAPE_IDS
        + emit_jsreact.SHAPE_IDS
        + emit_pyscript.SHAPE_IDS
        + emit_pyweb.SHAPE_IDS
        + emit_pydata.SHAPE_IDS
        + emit_pyml.SHAPE_IDS
        + emit_bash.SHAPE_IDS
    )
