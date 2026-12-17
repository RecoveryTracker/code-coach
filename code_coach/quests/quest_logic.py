"""Logic and flow: conditions, branches and loops read at a glance, then the Workbook's extra practice pages."""

from code_coach.quests import Quest, brain, chapter, wb

ORDER = 122

QUEST = Quest(
    id="logic",
    title="Logic and flow",
    goal="Say which branch runs and how many times a loop goes round, at a glance and without miscounting.",
    blurb="and, or and not, truth tables and ternaries, then nested loops, break and continue, while loops and "
          "the loop variable afterwards - in Python and JavaScript - then a second round of beginner pages to "
          "make it stick.",
    after="Next: Debugging by eye - the same reading, aimed at code that is wrong.",
    chapters=(
        chapter(
            "Conditions",
            "Which value an and/or gives back, which branch runs, two conditions that mean the same thing.",
            brain("python", "logic_value", "logic_branch", "logic_same", "logic_table", "logic_ternary",
                  "logic_range", "logic_classic"),
            brain("javascript", "logic_value", "logic_branch", "logic_same", "logic_table", "logic_ternary",
                  "logic_range", "logic_classic", "logic_bits"),
        ),
        chapter(
            "Loops",
            "Nested counts, break and continue, while loops step by step, and what the loop variable holds after.",
            brain("python", "loop_nested", "loop_break", "loop_while", "loop_enum", "loop_after", "recall"),
            brain("javascript", "loop_total", "loop_nested", "loop_break", "loop_while", "loop_comp", "loop_enum",
                  "loop_after", "recall"),
        ),
        chapter(
            "More practice in Python",
            "The extra pages behind the first lessons: printing, ranges, totals, filtering, while loops, lists.",
            wb("python", "57-80"),
        ),
        chapter(
            "More practice in JavaScript",
            "The same extra pages, written in JavaScript.",
            wb("javascript", "57-80"),
        ),
    ),
)
