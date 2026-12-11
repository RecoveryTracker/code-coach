"""Data types: what a value IS in Python, JavaScript, C and SQL - and the traps where the languages disagree."""

from code_coach.quests import Quest, brain, chapter, concepts, of

ORDER = 25

QUEST = Quest(
    id="data-types",
    title="Data types, everywhere",
    goal="Say what type a value has and what an operation does to it, in Python, JavaScript, C and SQL.",
    blurb="Numbers, text, true/false and nothing: the same four ideas in four languages that each bend them "
          "differently. Integer division, floats that do not add up, truthiness, NULL - one chapter per language, "
          "then the interview questions that tie them together.",
    after="Next: Floating Point & Numerics in Concepts, and the Brain Drills Shuffle in each language.",
    chapters=(
        chapter(
            "Python: values and their types",
            "int, float, str, bool and None; equality and identity; what changes in place.",
            brain("python", "type", "number", "equal", "truthy", "mutate", "eval"),
            of("predict", "predict-is-equal", "predict-alias"),
            concepts("python", "data-types"),
        ),
        chapter(
            "JavaScript: one number type and a lot of coercion",
            "number vs string, == vs ===, truthy and falsy, and what typeof says.",
            brain("javascript", "type", "number", "equal", "truthy", "mutate"),
            concepts("javascript", "js-types-coercion"),
        ),
        chapter(
            "C: sizes, signs and conversions",
            "Fixed-size integers, signed and unsigned, integer division, and what a cast really does.",
            brain("c", "c_int", "ct_convert", "ct_sizeof", "c_bits", "ct_enum"),
            of("predict", "predict-c-int-division", "predict-c-int-into-double", "predict-c-unsigned-char-wrap",
               "predict-c-char-arithmetic", "predict-c-float-format"),
            of("bughunt", "hunt-c-int-average"),
        ),
        chapter(
            "SQL: NULL and type affinity",
            "Integer division again, NULL in comparisons and counts, and how SQLite decides a column's type.",
            brain("sql", "sql_null", "sql_scalar"),
            of("predict", "predict-sql-int-division", "predict-sql-avg-real", "predict-sql-null-compare",
               "predict-sql-count-null"),
            concepts("sql", "floating-point", "json-data-formats"),
        ),
    ),
)
