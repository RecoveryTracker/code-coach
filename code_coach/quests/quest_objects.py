"""Objects and identity: two names for one thing, copies, classes, and what a function can change."""

from code_coach.quests import Quest, brain, chapter, of, wb

ORDER = 124

QUEST = Quest(
    id="objects",
    title="Objects and identity",
    goal="Know when two names share one object, what a copy really copies, and what a function call can change.",
    blurb="Aliases and copies first, then what passing a value into a function does, then classes - shared and "
          "own attributes, isinstance, how an object prints - then the bugs all of that causes.",
    after="Next: Python deep dive - the data model behind every class.",
    chapters=(
        chapter(
            "Two names, one object",
            "Aliasing, shallow and deep copies, += against +, and the grid made with *.",
            of("trace", "trace-py-alias", "trace-alias-array", "trace-py-copy", "trace-copy-array",
               "trace-js-spread-nested", "trace-py-grid-times", "trace-py-list-plus-equals", "trace-js-assign-order",
               "trace-py-swap", "trace-js-destructure-swap", "trace-py-tuple-unpack"),
            brain("python", "cls_same", "col_sets", "col_nested"),
            brain("javascript", "cls_same", "col_sets", "col_howmany", "col_minmax", "col_sort"),
            wb("python", "111-113"),
        ),
        chapter(
            "Into a function and back",
            "A number passed in, a list passed in, defaults made once, closures and shadowed names.",
            of("trace", "trace-param-is-a-copy", "trace-object-in-function", "trace-py-default-list",
               "trace-py-shadow-global", "trace-shadowed", "trace-no-shadow", "trace-js-closure-counter",
               "trace-js-var-in-closures", "trace-py-late-binding"),
            brain("python", "fn_pass", "fn_closure", "fn_calls", "fn_args", "fn_mfr"),
            brain("javascript", "fn_pass", "fn_defaults", "fn_calls", "fn_args", "fn_recur"),
        ),
        chapter(
            "Classes",
            "Class and instance attributes, isinstance, counters, printing, properties and the comparison methods.",
            brain("python", "cls_shared", "cls_isa", "cls_counter", "cls_print"),
            brain("javascript", "cls_method", "cls_shared", "cls_isa", "cls_counter", "cls_print"),
            wb("python", "141-145", "178", "181-182"),
        ),
        chapter(
            "The bugs it causes",
            "Every word gets every tag, one refund too many, a generator read twice.",
            of("bughunt", "hunt-shared-default", "hunt-js-shared-tags", "hunt-js-shared-buckets",
               "hunt-remove-while-looping", "hunt-used-up-generator"),
            of("errors", "err-py-unbound-local", "err-py-class-not-instance", "err-py-unhashable",
               "err-py-dict-changed"),
        ),
    ),
)
