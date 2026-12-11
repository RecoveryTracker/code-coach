"""Interview ready: the questions an interview asks that are not coding problems, as a route through Concepts."""

from code_coach.quests import Quest, chapter, concepts

ORDER = 15

QUEST = Quest(
    id="interview",
    title="Interview ready",
    goal="Answer the common non-coding interview questions out loud, without notes.",
    blurb="Every objective is a Concepts topic: read each question, say your answer, then show the real one and "
          "mark whether you had it. A topic ticks once you have seen every question in it. General questions "
          "first (JSON, data types, data structures, Git), then Python and the web, then the stories behind it.",
    after="Next: go back over everything marked Not yet (the Not yet filter in each topic), then the LeetCode tab.",
    chapters=(
        chapter(
            "The basics every interview touches",
            "What a JSON file is, data types, Big-O, objects, Git, databases, and talking about your work.",
            concepts("python", "json-data-formats", "data-types", "data-structures-big-o", "oop-basics",
                     "git-version-control", "databases-general", "behavioural"),
        ),
        chapter(
            "Python and the web",
            "Your main language's own questions, and how the web works underneath.",
            concepts("python", "python-semantics", "py-names-mutability", "py-data-structures", "py-testing",
                     "web-http-fetch-caching", "web-security-storage"),
        ),
        chapter(
            "Memory, versions and culture",
            "How memory is managed, which version of each language is current, and the people and stories "
            "programmers are expected to know.",
            concepts("python", "managed-memory", "latest-versions", "history-python", "history-javascript",
                     "cs-pioneers", "cs-folklore", "cs-laws", "famous-bugs"),
        ),
    ),
)
