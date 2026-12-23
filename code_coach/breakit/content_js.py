"""Break it: the JavaScript rounds. `solve` (Python) keeps the promise; `code` does not quite."""

from __future__ import annotations

from code_coach.breakit import Crack, Round

#: Every name a plain {} already answers to (Object.prototype); a test asks node for the list.
BUILT_IN_NAMES = frozenset({
    "constructor", "__defineGetter__", "__defineSetter__", "hasOwnProperty", "__lookupGetter__", "__lookupSetter__",
    "isPrototypeOf", "propertyIsEnumerable", "toString", "valueOf", "__proto__", "toLocaleString"})


def _r(id, title, level, name, params, types, promise, send, code, solve, *cracks, **more):
    return Round(id=id, title=title, language="javascript", level=level, name=name, params=params, types=types,
                 promise=promise, send=send, code=code.strip() + "\n", solve=solve, cracks=cracks, **more)


def _price(total, percent):
    return total * (100 - (10 if percent is None else percent)) / 100


def _price_allows(total, percent):
    if total < 0:
        return "The total has to be 0 or more."
    return "" if percent is None or 0 <= percent <= 100 else "The percent has to be from 0 to 100, or null."


def _misfiled(numbers):
    """Whether sorting these as text puts them in the wrong order."""
    return sorted(numbers, key=str) != sorted(numbers)


ROUNDS = (
    _r("js-dashes", "Spaces to dashes", 1, "dashes", ("text",), ("text",),
       "Gives the text with every space turned into a dash.",
       "Any text in quotes.",
       """
function dashes(text) {
  return text.replace(" ", "-");
}
""", lambda text: text.replace(" ", "-"),
       Crack("second", "repeat", "The second space",
             "replace with a plain string changes only the first match. text.replaceAll(\" \", \"-\") changes them all.",
             "The promise says every. How many does replace change?", lambda text: text.count(" ") > 1, ("  ",))),

    _r("js-has", "Is it in there?", 1, "has", ("items", "wanted"), ("ints", "int"),
       "Says whether the wanted number is in the list.",
       "A list of whole numbers, then a number.",
       """
function has(items, wanted) {
  return items.indexOf(wanted) > 0;
}
""", lambda items, wanted: wanted in items,
       Crack("first", "edge", "In first place",
             "indexOf gives a position, and the first position is 0. So > 0 misses the first item. \"Not found\" is -1, "
             "so the check should be !== -1, or use items.includes(wanted).",
             "What does indexOf give for the very first item?",
             lambda items, wanted: items[:1] == [wanted], ([0], 0))),

    _r("js-spread", "The gap", 1, "gap", ("numbers",), ("ints",),
       "Gives the biggest number minus the smallest. With no numbers, the gap is 0.",
       "Any list of whole numbers.",
       """
function gap(numbers) {
  return Math.max(...numbers) - Math.min(...numbers);
}
""", lambda numbers: max(numbers) - min(numbers) if numbers else 0,
       Crack("empty", "nothing", "No numbers at all",
             "Math.max() of nothing is -Infinity and Math.min() of nothing is Infinity, so the gap comes out as "
             "-Infinity. No error, just a wild answer that travels on through your program.",
             "What could the biggest of nothing be?", lambda numbers: not numbers, ([],))),

    _r("js-digits", "Add the digits", 1, "addDigits", ("number",), ("int",),
       "Adds up the digits of a whole number: 123 gives 6. A minus sign is ignored, so -12 gives 3.",
       "Any whole number.",
       """
function addDigits(number) {
  let total = 0;
  for (const digit of String(number)) {
    total += Number(digit);
  }
  return total;
}
""", lambda number: sum(int(d) for d in str(abs(number))),
       Crack("minus", "negative", "The minus sign is a character too",
             "String(-1) is \"-1\", and Number(\"-\") is NaN. Anything plus NaN is NaN, so one bad character ruins the "
             "whole sum. String(Math.abs(number)) drops the sign first.",
             "Which characters are in the text of a number? Not only digits.", lambda number: number < 0, (-1,))),

    _r("js-discount", "The discount", 2, "price", ("total", "percent"), ("int", "int?"),
       "Takes a percent off the total. When percent is null, it uses the usual 10 percent.",
       "A total of 0 or more, then a percent from 0 to 100, or null.",
       """
function price(total, percent) {
  const off = percent || 10;
  return total * (100 - off) / 100;
}
""", _price,
       Crack("zero", "zero", "No discount at all",
             "|| takes the right side for anything falsy, and 0 is falsy, so \"no discount\" becomes the usual 10. "
             "percent ?? 10 only steps in for null and undefined.",
             "Which percents does || treat as missing?", lambda total, percent: percent == 0, (1, 0)),
       allows=_price_allows),

    _r("js-last", "The last few", 2, "lastFew", ("items", "count"), ("ints", "int"),
       "Gives the last count items of the list, in order. Asking for more than there are gives them all.",
       "A list of whole numbers, then a count of 0 or more.",
       """
function lastFew(items, count) {
  return items.slice(-count);
}
""", lambda items, count: items[-count:] if count else [],
       Crack("none", "zero", "The last none",
             "-0 is just 0, and slice(0) means \"from the start\", so asking for none gives you everything. "
             "items.slice(Math.max(0, items.length - count)) works for every count.",
             "slice(-count) counts back from the end. What is minus nothing?",
             lambda items, count: count == 0, ([0], 0)),
       allows=lambda items, count: "" if count >= 0 else "The count has to be 0 or more."),

    _r("js-shorten", "Shorten it", 2, "shorten", ("text", "most"), ("text", "int"),
       "Text of up to most characters comes back unchanged. Anything longer is cut and ends in ..., so that it is "
       "exactly most characters long.",
       "Any text, then a length of 3 or more.",
       """
function shorten(text, most) {
  if (text.length < most) return text;
  return text.slice(0, most - 3) + "...";
}
""", lambda text, most: text if len(text) <= most else text[:most - 3] + "...",
       Crack("fits", "edge", "It already fits",
             "Text of exactly the limit is allowed, but < sends it off to be cut. It should be <=. This is why you "
             "sometimes see a word end in ... when the whole word would have fitted.",
             "Try text that is exactly as long as allowed.", lambda text, most: len(text) == most, ("aaa", 3)),
       allows=lambda text, most: "" if most >= 3 else "The length has to be 3 or more."),

    _r("js-sort", "In order", 2, "inOrder", ("numbers",), ("ints",),
       "Gives the numbers from smallest to biggest.",
       "Any list of whole numbers.",
       """
function inOrder(numbers) {
  return [...numbers].sort();
}
""", sorted,
       Crack("digits", "order", "Ten comes before two",
             "sort() with nothing in the brackets compares items as text, and \"10\" comes before \"2\" the way \"ba\" "
             "comes before \"c\". Give it a rule: sort((a, b) => a - b).",
             "sort() compares as text. When do numbers and text disagree?",
             lambda numbers: _misfiled([n for n in numbers if n >= 0]), ([2, 10],)),
       Crack("negatives", "negative", "Below zero, backwards",
             "As text, \"-1\" comes before \"-2\", so negative numbers come out the wrong way round even with one digit "
             "each. The same rule fixes it: sort((a, b) => a - b).",
             "There is another way in, with only small numbers.",
             lambda numbers: _misfiled([n for n in numbers if n < 0]), ([-1, -2],))),

    _r("js-same", "The same list", 3, "sameList", ("first", "second"), ("texts", "texts"),
       "Says whether two lists hold the same texts in the same order.",
       "Two lists of texts.",
       """
function sameList(first, second) {
  return first.join() === second.join();
}
""", lambda first, second: first == second,
       Crack("nothing", "nothing", "Nothing, and a list of nothing",
             "[] joins to \"\", and so does [\"\"]. One list has no items and the other has one, but as text they look "
             "the same. Compare the lengths first.",
             "Can two different lists both join to empty text?",
             lambda first, second: not first or not second, ([], [""])),
       Crack("comma", "text", "A comma of your own",
             "join() puts commas between items, so a text that contains a comma looks like two items. Compare the "
             "items one by one instead of gluing them together.",
             "join() puts something between the items. What if it was already in one?",
             lambda first, second: any("," in x for x in first + second), ([","], ["", ""]))),

    _r("js-seen", "How many times?", 3, "timesSeen", ("words", "word"), ("texts", "text"),
       "Says how many times the word is in the list. A word that isn't there gives 0.",
       "A list of texts, then a text.",
       """
function timesSeen(words, word) {
  const counts = {};
  for (const w of words) {
    counts[w] = (counts[w] || 0) + 1;
  }
  return counts[word] || 0;
}
""", lambda words, word: words.count(word),
       Crack("built-in", "names", "A word that's already taken",
             "An empty {} isn't quite empty: every object comes with names like toString and valueOf. Look one up and "
             "you get a function instead of nothing. A Map has no such surprises.",
             "Even {} already has some names in it. What would {}.toString give you?",
             lambda words, word: word in BUILT_IN_NAMES, ([], "valueOf"))),
)
