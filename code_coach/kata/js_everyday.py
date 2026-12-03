"""Forms in JavaScript: the everyday jobs, not the interview patterns.

Chunking and zipping arrays, tidying text (title case, slugs, truncation,
padded columns), tallying with objects, grouping and de-duplicating records,
money and percentages, two dates a number of days apart, comparing two plain
values, reading a query string. None is hard; each has an edge a quick
version gets wrong.

The oracle is a Python function per kata, the expected values are plain JSON
values that mean the same in both languages, and `js_answer` is run through
the real driver in node against it. Dates are ISO strings and the answers use
Date.UTC, so nothing depends on the clock or the time zone.
"""

from __future__ import annotations

from code_coach.kata import Kata

FAMILY = "Everyday JavaScript"


def _chunk(items, size):
    if size < 1:
        return []
    return [items[i:i + size] for i in range(0, len(items), size)]


def _zip_pairs(a, b):
    return [[a[i], b[i]] for i in range(min(len(a), len(b)))]


def _title_case(text):
    return " ".join(w[:1].upper() + w[1:].lower() for w in text.split(" "))


def _format_row(name, qty):
    return name.ljust(8) + str(qty).rjust(4)


def _truncate_text(text, max):
    if len(text) <= max:
        return text
    return text[:max - 3] + "..."


def _url_slug(text):
    import re

    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _letter_counts(text):
    counts = {}
    for ch in text.lower():
        if "a" <= ch <= "z":
            counts[ch] = counts.get(ch, 0) + 1
    return counts


def _format_percent(part, total):
    if total == 0:
        return "0.0%"
    return f"{part / total * 100:.1f}%"


def _format_money(cents):
    whole, frac = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}${whole:,}.{frac:02d}"


def _group_by_key(items, key):
    groups = {}
    for item in items:
        groups.setdefault(item[key], []).append(item)
    return groups


def _dedupe_by(items, key):
    seen = set()
    out = []
    for item in items:
        if item[key] not in seen:
            seen.add(item[key])
            out.append(item)
    return out


def _days_between(start, end):
    import datetime

    a = datetime.date.fromisoformat(start)
    b = datetime.date.fromisoformat(end)
    return (b - a).days


def _parse_query(query):
    from urllib.parse import unquote

    if query.startswith("?"):
        query = query[1:]
    out = {}
    for piece in query.split("&"):
        if not piece:
            continue
        key, _, value = piece.partition("=")
        out[unquote(key.replace("+", " "))] = unquote(value.replace("+", " "))
    return out


def _deep_equal(a, b):
    if isinstance(a, dict):
        return (isinstance(b, dict) and a.keys() == b.keys()
                and all(_deep_equal(a[k], b[k]) for k in a))
    if isinstance(a, list):
        return (isinstance(b, list) and len(a) == len(b)
                and all(_deep_equal(x, y) for x, y in zip(a, b)))
    return type(a) is type(b) and a == b


_PEOPLE = [
    {"t": "red", "n": 1}, {"t": "blue", "n": 2}, {"t": "red", "n": 3},
]


EVERYDAY: tuple[Kata, ...] = (
    Kata(
        id="js-chunk-array", level=1, language="javascript", name="chunkArray", family=FAMILY,
        brief=(
            "Split the array into smaller arrays of length size, in order. "
            "The last one may be shorter. A size below 1 gives an empty "
            "array. The array you were given must not change."
        ),
        params=("items", "size"),
        example="chunkArray([1, 2, 3, 4, 5], 2) is [[1, 2], [3, 4], [5]]",
        hint="slice(i, i + size) for i going up in steps of size.",
        cases=(
            ([1, 2, 3, 4, 5], 2), ([], 3), ([1], 1), ([1, 2, 3], 3),
            ([1, 2, 3], 5), ([1, 2], 0), ([1, 2, 3, 4], 2),
            (["a", "b", "c"], 2), ([-1, -2, -3], 1), ([1, 2, 3], -1),
        ),
        solve=_chunk,
        checks=(
            (([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]]),
            (([], 3), []), (([1], 1), [[1]]),
            (([1, 2, 3], 5), [[1, 2, 3]]), (([1, 2], 0), []),
            ((["a", "b", "c"], 2), [["a", "b"], ["c"]]),
            (([-1, -2, -3], 1), [[-1], [-2], [-3]]),
        ),
        js_answer=(
            "function chunkArray(items, size) {\n"
            "  const out = [];\n"
            "  if (size < 1) return out;\n"
            "  for (let i = 0; i < items.length; i += size) {\n"
            "    out.push(items.slice(i, i + size));\n"
            "  }\n"
            "  return out;\n"
            "}"
        ),
    ),
    Kata(
        id="js-zip-pairs", level=1, language="javascript", name="zipPairs", family=FAMILY,
        brief=(
            "Pair up the two arrays position by position: [a[0], b[0]], "
            "[a[1], b[1]], and so on, stopping when the shorter one runs "
            "out."
        ),
        params=("a", "b"),
        example="zipPairs([1, 2, 3], [\"x\", \"y\"]) is [[1, \"x\"], [2, \"y\"]]",
        hint="The number of pairs is the smaller of the two lengths.",
        cases=(
            ([1, 2, 3], ["a", "b", "c"]), ([], [1]), ([1], [2]),
            ([1, 2, 3], ["x"]), ([1], []), ([], []), ([-1, 0], [5, 6]),
            (["a", "b"], [1, 2, 3]), ([1, 2], [3, 4]), ([0], [0]),
        ),
        solve=_zip_pairs,
        checks=(
            (([1, 2, 3], ["a", "b", "c"]), [[1, "a"], [2, "b"], [3, "c"]]),
            (([], [1]), []), (([1], [2]), [[1, 2]]),
            (([1, 2, 3], ["x"]), [[1, "x"]]),
            (([-1, 0], [5, 6]), [[-1, 5], [0, 6]]),
        ),
        js_answer=(
            "function zipPairs(a, b) {\n"
            "  const n = Math.min(a.length, b.length);\n"
            "  return Array.from({ length: n }, (_, i) => [a[i], b[i]]);\n"
            "}"
        ),
    ),
    Kata(
        id="js-headline", level=1, language="javascript", name="toHeadline", family=FAMILY,
        brief=(
            "Make the first letter of every space-separated word a capital "
            "and the rest lower case. Keep the spaces exactly as they were."
        ),
        params=("text",),
        example="toHeadline(\"hELLO wORLD\") is \"Hello World\"",
        hint=(
            "Split on a single space, fix each word, join on a single "
            "space - doubled spaces survive because the empty words do."
        ),
        cases=(
            ("hello world",), ("",), ("a",), ("HELLO",), ("the  quick",),
            ("mIxEd cAsE",), ("x y z",), ("o'neil",), ("123 go",),
            (" lead",),
        ),
        solve=_title_case,
        checks=(
            (("hello world",), "Hello World"), (("",), ""), (("a",), "A"),
            (("HELLO",), "Hello"), (("the  quick",), "The  Quick"),
            (("mIxEd cAsE",), "Mixed Case"), ((" lead",), " Lead"),
        ),
        js_answer=(
            "function toHeadline(text) {\n"
            "  return text\n"
            "    .split(\" \")\n"
            "    .map((w) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase())\n"
            "    .join(\" \");\n"
            "}"
        ),
    ),
    Kata(
        id="js-format-row", level=2, language="javascript", name="formatRow", family=FAMILY,
        brief=(
            "Make one line of a table: the name padded with spaces on the "
            "right to 8 characters, followed by the quantity padded with "
            "spaces on the left to 4 characters. Never cut anything off: "
            "a longer name or number simply makes the line longer."
        ),
        params=("name", "qty"),
        example="formatRow(\"tea\", 2) is \"tea     \" followed by \"   2\"",
        hint="padEnd for the name, then String(qty).padStart for the number.",
        cases=(
            ("tea", 2), ("", 0), ("a", -1), ("bread", 12),
            ("pineapples", 5), ("jam", 1000), ("x", 10000), ("oat", -25),
            ("ab", 7), ("eggs", 100),
        ),
        solve=_format_row,
        checks=(
            (("tea", 2), "tea     " + "   2"), (("", 0), "        " + "   0"),
            (("a", -1), "a       " + "  -1"),
            (("pineapples", 5), "pineapples" + "   5"),
            (("x", 10000), "x       " + "10000"),
        ),
        js_answer=(
            "function formatRow(name, qty) {\n"
            "  return name.padEnd(8) + String(qty).padStart(4);\n"
            "}"
        ),
    ),
    Kata(
        id="js-truncate-text", level=2, language="javascript", name="truncateText", family=FAMILY,
        brief=(
            "If the text is no longer than max characters, return it. "
            "Otherwise return the start of it followed by three dots, so "
            "that the whole result is exactly max characters long. max is "
            "always at least 3."
        ),
        params=("text", "max"),
        example="truncateText(\"hello world\", 8) is \"hello...\"",
        hint="The dots use up 3 of the characters you are allowed.",
        cases=(
            ("hello world", 8), ("hi", 5), ("", 3), ("a", 3), ("abc", 3),
            ("abcd", 3), ("exactly", 7), ("exactly!", 7),
            ("long sentence here", 10), ("x", 10),
        ),
        solve=_truncate_text,
        checks=(
            (("hello world", 8), "hello..."), (("hi", 5), "hi"),
            (("", 3), ""), (("a", 3), "a"), (("abc", 3), "abc"),
            (("abcd", 3), "..."), (("exactly!", 7), "exac..."),
        ),
        js_answer=(
            "function truncateText(text, max) {\n"
            "  if (text.length <= max) return text;\n"
            "  return text.slice(0, max - 3) + \"...\";\n"
            "}"
        ),
    ),
    Kata(
        id="js-url-slug", level=2, language="javascript", name="slugFromTitle", family=FAMILY,
        brief=(
            "Turn a title into a URL slug: lower case, every run of "
            "characters that are not letters a-z or digits replaced by a "
            "single hyphen, and no hyphen at the start or the end. The text "
            "is plain ASCII."
        ),
        params=("text",),
        example="slugFromTitle(\"Hello, World!\") is \"hello-world\"",
        hint=(
            "One replace with a regular expression and the g flag does the "
            "runs; a second one trims the hyphens off both ends."
        ),
        cases=(
            ("Hello, World!",), ("",), ("a",), ("  Spaces  everywhere ",),
            ("---",), ("Rock & Roll",), ("C3PO rules",),
            ("Already-slugged",), ("!!A!!",), ("100% sure",),
        ),
        solve=_url_slug,
        checks=(
            (("Hello, World!",), "hello-world"), (("",), ""),
            (("a",), "a"), (("  Spaces  everywhere ",), "spaces-everywhere"),
            (("---",), ""), (("Rock & Roll",), "rock-roll"),
            (("100% sure",), "100-sure"),
        ),
        js_answer=(
            "function slugFromTitle(text) {\n"
            "  return text\n"
            "    .toLowerCase()\n"
            "    .replace(/[^a-z0-9]+/g, \"-\")\n"
            "    .replace(/^-+|-+$/g, \"\");\n"
            "}"
        ),
    ),
    Kata(
        id="js-letter-counts", level=2, language="javascript", name="letterCounts", family=FAMILY,
        brief=(
            "Return an object counting how many times each letter a-z "
            "appears in the text, ignoring case. Other characters are not "
            "counted. Keys appear in the order the letters were first seen. "
            "No letters gives an empty object."
        ),
        params=("text",),
        example="letterCounts(\"Banana\") is { b: 1, a: 3, n: 2 }",
        hint="Lower-case it, then add one to counts[ch] for each letter.",
        cases=(
            ("banana",), ("",), ("a",), ("Aa",), ("a b!",), ("123",),
            ("Hello",), ("zzz",), ("abcabc",), ("-a-",),
        ),
        solve=_letter_counts,
        checks=(
            (("banana",), {"b": 1, "a": 3, "n": 2}), (("",), {}),
            (("a",), {"a": 1}), (("Aa",), {"a": 2}),
            (("a b!",), {"a": 1, "b": 1}), (("123",), {}),
            (("Hello",), {"h": 1, "e": 1, "l": 2, "o": 1}),
        ),
        js_answer=(
            "function letterCounts(text) {\n"
            "  const counts = {};\n"
            "  for (const ch of text.toLowerCase()) {\n"
            "    if (ch >= \"a\" && ch <= \"z\") counts[ch] = (counts[ch] || 0) + 1;\n"
            "  }\n"
            "  return counts;\n"
            "}"
        ),
    ),
    Kata(
        id="js-format-percent", level=2, language="javascript", name="formatPercent", family=FAMILY,
        brief=(
            "Return part as a percentage of total, with one digit after the "
            "point and a % sign. If total is 0, return \"0.0%\"."
        ),
        params=("part", "total"),
        example="formatPercent(1, 3) is \"33.3%\"",
        hint="part / total * 100, then toFixed(1) does the rounding.",
        cases=(
            (1, 4), (0, 5), (5, 0), (1, 3), (2, 3), (3, 3), (-1, 4),
            (1, 8), (1, 6), (7, 9),
        ),
        solve=_format_percent,
        checks=(
            ((1, 4), "25.0%"), ((0, 5), "0.0%"), ((5, 0), "0.0%"),
            ((1, 3), "33.3%"), ((2, 3), "66.7%"), ((3, 3), "100.0%"),
            ((-1, 4), "-25.0%"), ((7, 9), "77.8%"),
        ),
        js_answer=(
            "function formatPercent(part, total) {\n"
            "  if (total === 0) return \"0.0%\";\n"
            "  return ((part / total) * 100).toFixed(1) + \"%\";\n"
            "}"
        ),
    ),
    Kata(
        id="js-format-money", level=3, language="javascript", name="formatMoney", family=FAMILY,
        brief=(
            "cents is a whole number of cents. Return it as dollars with a "
            "$ sign, commas between groups of three digits, and always two "
            "digits after the point. A negative amount has the minus sign "
            "in front of the $. Do not use toLocaleString."
        ),
        params=("cents",),
        example="formatMoney(123456) is \"$1,234.56\"",
        hint=(
            "Work on the absolute value: dollars are cents divided by 100 "
            "rounded down, the remainder is the cents. Put commas in with "
            "a regular expression on the dollars."
        ),
        cases=(
            (0,), (5,), (99,), (100,), (123456,), (100000,), (99999,),
            (-5,), (-123456789,), (1000000000,),
        ),
        solve=_format_money,
        checks=(
            ((0,), "$0.00"), ((5,), "$0.05"), ((100,), "$1.00"),
            ((123456,), "$1,234.56"), ((99999,), "$999.99"),
            ((-5,), "-$0.05"), ((-123456789,), "-$1,234,567.89"),
            ((1000000000,), "$10,000,000.00"),
        ),
        js_answer=(
            "function formatMoney(cents) {\n"
            "  const abs = Math.abs(cents);\n"
            "  const whole = String(Math.floor(abs / 100)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, \",\");\n"
            "  const frac = String(abs % 100).padStart(2, \"0\");\n"
            "  return (cents < 0 ? \"-\" : \"\") + \"$\" + whole + \".\" + frac;\n"
            "}"
        ),
    ),
    Kata(
        id="js-group-by-key", level=3, language="javascript", name="groupByKey", family=FAMILY,
        brief=(
            "items is an array of objects, and each has a word as the value "
            "of the property named key. Return an object whose keys are "
            "those words and whose values are arrays of the items with that "
            "word, in their original order. No items gives an empty object. "
            "The items must not change."
        ),
        params=("items", "key"),
        example="groupByKey([{ t: \"a\", n: 1 }, { t: \"b\", n: 2 }, { t: \"a\", n: 3 }], \"t\") is { a: [{ t: \"a\", n: 1 }, { t: \"a\", n: 3 }], b: [{ t: \"b\", n: 2 }] }",
        hint="obj[word] ??= [] then push: create the array the first time.",
        cases=(
            (_PEOPLE, "t"), ([], "t"), ([{"t": "x"}], "t"),
            ([{"c": "red", "v": 1}, {"c": "red", "v": 2}], "c"),
            ([{"c": "red"}, {"c": "blue"}, {"c": "green"}], "c"),
            ([{"k": "a", "n": -1}], "k"),
            ([{"k": "a"}, {"k": "b"}, {"k": "a"}, {"k": "b"}], "k"),
            ([{"k": "z", "n": 0}, {"k": "y", "n": 0}], "k"),
            ([{"w": "no"}, {"w": "no"}, {"w": "no"}], "w"),
            ([{"k": "q", "n": 1}, {"k": "r", "n": 2}], "k"),
        ),
        solve=_group_by_key,
        checks=(
            ((_PEOPLE, "t"),
             {"red": [{"t": "red", "n": 1}, {"t": "red", "n": 3}],
              "blue": [{"t": "blue", "n": 2}]}),
            (([], "t"), {}), (([{"t": "x"}], "t"), {"x": [{"t": "x"}]}),
            (([{"k": "a"}, {"k": "b"}, {"k": "a"}, {"k": "b"}], "k"),
             {"a": [{"k": "a"}, {"k": "a"}], "b": [{"k": "b"}, {"k": "b"}]}),
        ),
        js_answer=(
            "function groupByKey(items, key) {\n"
            "  const groups = {};\n"
            "  for (const item of items) {\n"
            "    (groups[item[key]] ??= []).push(item);\n"
            "  }\n"
            "  return groups;\n"
            "}"
        ),
    ),
    Kata(
        id="js-dedupe-by", level=3, language="javascript", name="dedupeBy", family=FAMILY,
        brief=(
            "items is an array of objects. Keep only the first object for "
            "each distinct value of the property named key, in their "
            "original order, and return them as a new array. The items "
            "must not change."
        ),
        params=("items", "key"),
        example="dedupeBy([{ id: 1, v: \"a\" }, { id: 1, v: \"b\" }], \"id\") is [{ id: 1, v: \"a\" }]",
        hint="A Set of the values already seen answers 'have I met this one?'.",
        cases=(
            ([{"id": 1, "v": "a"}, {"id": 2, "v": "b"}, {"id": 1, "v": "c"}], "id"),
            ([], "id"), ([{"id": 5}], "id"),
            ([{"id": 1}, {"id": 1}, {"id": 1}], "id"),
            ([{"id": -1, "v": 1}, {"id": 0, "v": 2}, {"id": -1, "v": 3}], "id"),
            ([{"n": "a", "x": 1}, {"n": "b", "x": 1}], "x"),
            ([{"n": "a", "x": 1}, {"n": "b", "x": 1}], "n"),
            ([{"id": 3}, {"id": 2}, {"id": 1}], "id"),
            ([{"id": 2, "v": "x"}, {"id": 1, "v": "y"}, {"id": 2, "v": "z"}, {"id": 1, "v": "w"}], "id"),
            ([{"id": 0}], "id"),
        ),
        solve=_dedupe_by,
        checks=(
            (([{"id": 1, "v": "a"}, {"id": 2, "v": "b"}, {"id": 1, "v": "c"}], "id"),
             [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]),
            (([], "id"), []), (([{"id": 5}], "id"), [{"id": 5}]),
            (([{"id": 1}, {"id": 1}, {"id": 1}], "id"), [{"id": 1}]),
            (([{"n": "a", "x": 1}, {"n": "b", "x": 1}], "x"), [{"n": "a", "x": 1}]),
        ),
        js_answer=(
            "function dedupeBy(items, key) {\n"
            "  const seen = new Set();\n"
            "  const out = [];\n"
            "  for (const item of items) {\n"
            "    if (!seen.has(item[key])) {\n"
            "      seen.add(item[key]);\n"
            "      out.push(item);\n"
            "    }\n"
            "  }\n"
            "  return out;\n"
            "}"
        ),
    ),
    Kata(
        id="js-days-between", level=3, language="javascript", name="daysBetween", family=FAMILY,
        brief=(
            "Both arguments are dates written \"YYYY-MM-DD\". Return how "
            "many whole days it is from the first to the second: 0 for the "
            "same day, negative if the second comes first. Leap years "
            "count. Use Date.UTC so the time zone cannot matter."
        ),
        params=("start", "end"),
        example="daysBetween(\"2024-02-28\", \"2024-03-01\") is 2",
        hint=(
            "Split on \"-\", turn the parts into numbers (months count from "
            "0 in Date.UTC), subtract the two timestamps and divide by "
            "86400000."
        ),
        edge_note=(
            "A date is always ten characters, so the boundary is in the "
            "meaning: the same day, a leap day, a year end and a second "
            "date that comes first."
        ),
        cases=(
            ("2024-01-01", "2024-01-31"), ("2024-01-01", "2024-01-01"),
            ("2024-02-28", "2024-03-01"), ("2023-02-28", "2023-03-01"),
            ("2024-03-01", "2024-02-28"), ("2023-12-31", "2024-01-01"),
            ("2000-01-01", "2001-01-01"), ("1999-12-31", "2000-03-01"),
            ("2024-01-01", "2025-01-01"), ("2024-12-25", "2024-01-01"),
        ),
        solve=_days_between,
        checks=(
            (("2024-01-01", "2024-01-31"), 30),
            (("2024-01-01", "2024-01-01"), 0),
            (("2024-02-28", "2024-03-01"), 2),
            (("2023-02-28", "2023-03-01"), 1),
            (("2024-03-01", "2024-02-28"), -2),
            (("2000-01-01", "2001-01-01"), 366),
            (("1999-12-31", "2000-03-01"), 61),
            (("2024-12-25", "2024-01-01"), -359),
        ),
        js_answer=(
            "function daysBetween(start, end) {\n"
            "  const stamp = (s) => {\n"
            "    const [y, m, d] = s.split(\"-\").map(Number);\n"
            "    return Date.UTC(y, m - 1, d);\n"
            "  };\n"
            "  return Math.round((stamp(end) - stamp(start)) / 86400000);\n"
            "}"
        ),
    ),
    Kata(
        id="js-query-to-object", level=4, language="javascript", name="queryToObject", family=FAMILY,
        brief=(
            "Turn a query string into an object of strings. A leading ? is "
            "ignored. Pairs are separated by &, and each pair splits at its "
            "first =; a pair with no = has the value \"\". Empty pieces are "
            "skipped. A + means a space, and %XX escapes are decoded (in "
            "keys and values). If a key repeats, the last value wins."
        ),
        params=("query",),
        example="queryToObject(\"?name=Ann+Lee&id=7\") is { name: \"Ann Lee\", id: \"7\" }",
        hint=(
            "Replace + with a space BEFORE decodeURIComponent, because a "
            "decoded %2B is a real plus sign. Split each pair on its first "
            "= with indexOf and slice."
        ),
        cases=(
            ("a=1&b=2",), ("",), ("?x=y",), ("name=Ann+Lee",), ("k",),
            ("a=1&a=2",), ("q=a%26b&r=%3D",), ("a=&b=2",), ("?",),
            ("x=1=2",),
        ),
        solve=_parse_query,
        checks=(
            (("a=1&b=2",), {"a": "1", "b": "2"}), (("",), {}),
            (("?x=y",), {"x": "y"}), (("name=Ann+Lee",), {"name": "Ann Lee"}),
            (("k",), {"k": ""}), (("a=1&a=2",), {"a": "2"}),
            (("q=a%26b&r=%3D",), {"q": "a&b", "r": "="}),
            (("a=&b=2",), {"a": "", "b": "2"}), (("?",), {}),
            (("x=1=2",), {"x": "1=2"}),
        ),
        js_answer=(
            "function queryToObject(query) {\n"
            "  const text = query.startsWith(\"?\") ? query.slice(1) : query;\n"
            "  const decode = (s) => decodeURIComponent(s.replace(/\\+/g, \" \"));\n"
            "  const out = {};\n"
            "  for (const piece of text.split(\"&\")) {\n"
            "    if (piece === \"\") continue;\n"
            "    const at = piece.indexOf(\"=\");\n"
            "    if (at === -1) out[decode(piece)] = \"\";\n"
            "    else out[decode(piece.slice(0, at))] = decode(piece.slice(at + 1));\n"
            "  }\n"
            "  return out;\n"
            "}"
        ),
    ),
    Kata(
        id="js-deep-equal", level=4, language="javascript", name="deepEqual", family=FAMILY,
        brief=(
            "Return true if the two values are equal all the way down. "
            "Values are numbers, strings, booleans, null, arrays and plain "
            "objects. Arrays must match in order; objects must have the "
            "same keys, in any order. 1 and \"1\" are not equal, and nor "
            "are 1 and true. Neither value may change."
        ),
        params=("a", "b"),
        example="deepEqual({ a: [1, { b: 2 }] }, { a: [1, { b: 2 }] }) is true",
        hint=(
            "=== settles the simple values. For two objects (or two arrays) "
            "compare how many keys they have, then each key's values "
            "recursively. typeof null is \"object\", so rule null out first."
        ),
        cases=(
            ([1, 2], [1, 2]), ([], []), ({"a": 1, "b": 2}, {"b": 2, "a": 1}),
            ({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]}), ([1, 2], [2, 1]),
            ({"a": 1}, {"a": 1, "b": 2}), (1, "1"), (1, True),
            (None, None), ({"a": None}, {}), ([1], {"0": 1}), (0, -1),
        ),
        solve=_deep_equal,
        checks=(
            (([1, 2], [1, 2]), True), (([], []), True),
            (({"a": 1, "b": 2}, {"b": 2, "a": 1}), True),
            (({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]}), True),
            (([1, 2], [2, 1]), False), (({"a": 1}, {"a": 1, "b": 2}), False),
            ((1, "1"), False), ((1, True), False), ((None, None), True),
            (({"a": None}, {}), False), (([1], {"0": 1}), False),
        ),
        js_answer=(
            "function deepEqual(a, b) {\n"
            "  if (a === b) return true;\n"
            "  if (typeof a !== \"object\" || typeof b !== \"object\") return false;\n"
            "  if (a === null || b === null) return false;\n"
            "  if (Array.isArray(a) !== Array.isArray(b)) return false;\n"
            "  const keys = Object.keys(a);\n"
            "  if (keys.length !== Object.keys(b).length) return false;\n"
            "  return keys.every(\n"
            "    (k) => Object.prototype.hasOwnProperty.call(b, k) && deepEqual(a[k], b[k])\n"
            "  );\n"
            "}"
        ),
    ),
)
