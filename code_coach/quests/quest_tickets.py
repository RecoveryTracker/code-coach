"""The ticket queue: both Tickets codebases, every ticket, in order."""

from code_coach.quests import Quest, chapter, of

ORDER = 136

QUEST = Quest(
    id="tickets",
    title="The ticket queue",
    goal="Take a ticket in a codebase you did not write, change it, and keep everything that worked working.",
    blurb="Both team codebases on the Tickets tab, every ticket in order: bugs from users, new features, and "
          "pulling a piece out so another part of the team can use it.",
    after="Next: Case files - a bug report and a program, with no ticket saying where to look.",
    chapters=(
        chapter(
            "The shop",
            "Prices on the receipt, discount codes and their minimum spend, stock that runs out, repeated lines, "
            "then a function the website needs too.",
            of("tickets", "shop-1", "shop-2", "shop-3", "shop-4", "shop-5", "shop-6"),
        ),
        chapter(
            "The task board",
            "Finished tasks that look overdue, a search box and its empty case, sorting by date, a workload count, "
            "then the rule everyone repeats pulled out into one function.",
            of("tickets", "board-1", "board-2", "board-3", "board-4", "board-5", "board-6"),
        ),
    ),
)
