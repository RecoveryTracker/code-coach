"""Data analysis: count, group and summarise data in Python, then ask the same questions in SQL and JavaScript."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 100

QUEST = Quest(
    id="data-analysis",
    title="Data analysis",
    goal="Take a file of records and answer questions about it: totals, groups, top tens, averages, trends.",
    blurb="Counting and grouping in Python first, then reading real files (CSV, JSON, dates, money), then the "
          "same questions asked in SQL and JavaScript - and the Case files, where the data hides an answer.",
    after="Next: Machine learning foundations, and Databases.",
    chapters=(
        chapter(
            "Counting and grouping in Python",
            "Counter, defaultdict, sorting by a value, groupby and the statistics module.",
            wb("python", "counter-use", "defaultdict-count", "defaultdict-group", "sort-by-value", "dict-of-lists",
               "most-common-use", "groupby-use", "itemgetter-sort", "statistics-use"),
            brain("python", "col_lookup", "col_minmax", "col_sort", "col_howmany"),
        ),
        chapter(
            "Real files and real data",
            "Read and write CSV and JSON, parse dates, keep money exact, and the data practice pages.",
            wb("python", "csv-read", "csv-write", "json-round", "file-lines", "date-format", "strptime-use",
               "decimal-money", "362-371"),
            concepts("python", "json-data-formats", "py-data-numerics"),
        ),
        chapter(
            "The same questions in SQL and JavaScript",
            "GROUP BY, window functions and ranks in SQL; find, group, sort and tally in JavaScript; then "
            "investigate.",
            wb("sql", "19-24"),
            brain("sql", "sql_group", "sql_window", "sq_agg"),
            wb("javascript", "178-187"),
            of("cases", "case-library", "case-trophy", "case-deliveries", "case-receipts", "case-arcade"),
        ),
    ),
)
