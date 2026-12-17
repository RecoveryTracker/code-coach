"""Regular expressions from zero: every Regex tab puzzle, easiest first."""

from code_coach.quests import Quest, chapter, of

ORDER = 134

QUEST = Quest(
    id="regex",
    title="Regular expressions from zero",
    goal="Write a pattern that finds what you want and leaves the rest alone, without looking anything up.",
    blurb="Every puzzle on the Regex tab, in order: single characters and sets, then how many, then where on the "
          "line, then pulling pieces out, then real formats, then looking around a match.",
    after="Next: Strings and text - the Python and JavaScript string methods that do the simple cases faster.",
    chapters=(
        chapter(
            "One character at a time",
            "A word, a digit, a real full stop, a set of letters, anything but those, capitals, any one character.",
            of("regex", "rx-literal", "rx-digit", "rx-escape-dot", "rx-set", "rx-negated-set", "rx-case",
               "rx-any-char", "rx-range"),
        ),
        chapter(
            "How many",
            "Exactly five, one or more, maybe one, spaces and tabs, between two and four.",
            of("regex", "rx-exact-count", "rx-plus", "rx-optional", "rx-whitespace", "rx-count-range"),
        ),
        chapter(
            "Where on the line",
            "Nothing else on the line, this or that, spaces at the end, lines that are not comments, whole words.",
            of("regex", "rx-anchors", "rx-alternation", "rx-trailing-space", "rx-not-comment", "rx-word-boundary"),
        ),
        chapter(
            "Pulling pieces out",
            "Capture groups for a year and a file name, then the formats people type: phones, emails, colours, logs.",
            of("regex", "rx-capture-year", "rx-capture-filename", "rx-phone", "rx-email", "rx-hex-colour",
               "rx-log-level"),
        ),
        chapter(
            "Real formats, and looking around",
            "IP addresses, dates and times that are really valid, lazy matching, a word twice, then lookarounds.",
            of("regex", "rx-ipv4", "rx-iso-date", "rx-24-hour", "rx-lazy", "rx-backreference",
               "rx-negative-lookahead", "rx-lookahead-rules", "rx-lookbehind"),
        ),
    ),
)
