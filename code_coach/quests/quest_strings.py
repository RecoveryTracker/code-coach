"""Strings and text: finding, replacing, formatting and checking text in Python and JavaScript."""

from code_coach.quests import Quest, brain, chapter, of, wb

ORDER = 130

QUEST = Quest(
    id="strings",
    title="Strings and text",
    goal="Find, cut, replace, format and check text without reaching for the documentation.",
    blurb="Quick drills on finding, replacing and formatting, then the Python and JavaScript pages on tidying, "
          "padding and regular expressions, then the bugs text causes: spaces, capitals and numbers that are "
          "really strings.",
    after="Next: the Regex tab - write patterns that find these strings and leave those alone.",
    chapters=(
        chapter(
            "Read text at a glance",
            "Where find lands, what replace changes, how a format spec pads, and the codes behind each letter.",
            brain("python", "str_find", "str_replace", "str_format", "str_math", "str_codes", "str_check"),
            brain("javascript", "str_format", "str_math", "str_check"),
            of("trace", "trace-py-slice", "trace-py-str-immutable", "trace-py-dict-order"),
        ),
        chapter(
            "Text in Python",
            "Quotes, looping over letters, number formats, tidying, prefixes, wrapping, casefold, templates, regex.",
            wb("python", "69", "79", "129-130", "138", "150", "152", "224", "238", "258", "276-277", "279-280"),
        ),
        chapter(
            "Text in JavaScript",
            "Padding, tagged templates, matchAll, String.raw, building strings, then regular expressions.",
            wb("javascript", "114", "126", "138", "153", "165", "168-175"),
        ),
        chapter(
            "The bugs text causes",
            "Two spaces, a capital that sorts first, lstrip taking letters, 023 items and 1,000 plus 50.",
            of("bughunt", "hunt-tag-substring", "hunt-upper-thrown-away", "hunt-double-space", "hunt-capitals-first",
               "hunt-lstrip-characters", "hunt-common-word", "hunt-max-of-dict", "hunt-string-ids",
               "hunt-js-item-count", "hunt-js-donations-comma", "hunt-js-room-order", "hunt-js-allergens"),
            of("errors", "err-py-str-plus-int", "err-py-int-of-word", "err-py-str-index"),
        ),
    ),
)
