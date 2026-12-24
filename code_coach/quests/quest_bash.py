"""Bash from zero: the Bash book in four steps, with the shell and Linux cards alongside.

The Workbook leads every chapter and the Concepts cards follow, as the user prefers.
"""

from code_coach.quests import Quest, chapter, concepts, wb

ORDER = 13

QUEST = Quest(
    id="bash",
    title="Bash from zero",
    goal="Use the terminal without fear, and write a small script when a job is worth doing twice.",
    blurb="Printing and looking around first, then files and columns, then loops and decisions, and finally the tools "
          "that turn a log file into an answer. Every script runs in a practice folder walled off from your own files.",
    after="Next: write a script for something you do by hand every week, and the Bash Gotchas deck for the traps.",
    chapters=(
        chapter(
            "First commands",
            "Printing, variables, arithmetic, then finding your way around files.",
            wb("bash", "1-8"),
            concepts("python", "bash-shell"),
        ),
        chapter(
            "Files and columns",
            "Making and moving files, sending output where you want it, and using one command inside another.",
            wb("bash", "9-12"),
            concepts("python", "linux-basics"),
        ),
        chapter(
            "Real scripts",
            "Decisions, loops, and changing text without leaving Bash.",
            wb("bash", "13-17"),
        ),
        chapter(
            "The power tools",
            "Functions, arrays, sed, awk, find, regular expressions, and whole reports from one line.",
            wb("bash", "18-25"),
        ),
    ),
)
