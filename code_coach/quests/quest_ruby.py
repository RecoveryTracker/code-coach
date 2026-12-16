"""Ruby from zero: the Ruby Workbook's first programs, then the same ideas again for practice."""

from code_coach.quests import Quest, chapter, concepts, of, wb  # noqa: F401 - not every language uses `of`

ORDER = 64

QUEST = Quest(
    id="ruby",
    title="Ruby from zero",
    goal="Write small Ruby programs - loops, lists, functions and strings - without looking anything up.",
    blurb="The same first programs every language starts with, written in Ruby: printing, numbers and loops, "
          "then lists, functions and strings, then a second round of every idea to make it stick.",
    after="Next: the Problems tab in Ruby.",
    chapters=(
        chapter(
            "Beginner: the first programs",
            "Printing, arithmetic, variables, loops and if - in Ruby.",
            wb("ruby", "1-25"),
            of("predict", "predict-ruby-puts-p-print", "predict-ruby-truthiness", "predict-ruby-division",
               "predict-ruby-ranges"),
            of("magnets", "magnet-ruby-define-before-call"),
            of("forms", "rb-sum-of-range", "rb-acronym-of"),
            concepts("ruby", "data-types"),
        ),
        chapter(
            "Building up: lists, functions, strings",
            "Lists and their totals, functions that take and return values, and walking through text.",
            wb("ruby", "26-48"),
            of("predict", "predict-ruby-symbol-keys", "predict-ruby-everything-object", "predict-ruby-each-returns",
               "predict-ruby-shared-string"),
            of("magnets", "magnet-ruby-each-with-index", "magnet-ruby-hash-count", "magnet-ruby-class",
               "magnet-ruby-yield"),
            of("errors", "err-rb-nil-from-missing-key", "err-rb-method-typo", "err-rb-undefined-local",
               "err-rb-string-plus-integer", "err-rb-fetch-missing-key", "err-rb-frozen-constant"),
            of("forms", "rb-letter-tally", "rb-min-max-spread", "rb-chunk-sums", "rb-dot-product"),
            concepts("ruby", "data-structures-big-o"),
        ),
        chapter(
            "Practice: every idea a second time",
            "The \"more\" pages: new exercises on the ideas you have already met, until they are easy.",
            wb("ruby", "57-80"),
            of("predict", "predict-ruby-array-new-shared", "predict-ruby-bang-frozen",
               "predict-ruby-yield-do-block", "predict-ruby-send-defined"),
            of("magnets", "magnet-ruby-rescue-ensure"),
            of("bughunt", "hunt-rb-zero-in-stock", "hunt-rb-each-not-map", "hunt-rb-whole-percent",
               "hunt-rb-missing-last-page", "hunt-rb-sort-bang", "hunt-rb-shared-default"),
            of("forms", "rb-group-by-first", "rb-nested-setting", "rb-money-label", "rb-rank-players",
               "rb-bug-average-rating", "rb-bug-squares-up-to", "rb-bug-double-each", "rb-bug-stock-status",
               "rb-bug-shout-all", "rb-bug-with-defaults"),
            concepts("ruby", "latest-versions"),
        ),
    ),
)
