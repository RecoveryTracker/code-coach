"""SQL from zero: the SQL Workbook pages with the drills and puzzles that read the same ideas back."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 35

QUEST = Quest(
    id="sql",
    title="SQL from zero",
    goal="Write the queries an interview or a real app asks for: filter, group, join, and number rows.",
    blurb="SELECT and WHERE first, then counting and grouping, then joins and subqueries, then window functions "
          "and changing data safely - each chapter with quick drills and the SQL interview questions.",
    after="Next: Case files (real investigations in SQL) and the Web Lab's SQL injection challenges.",
    chapters=(
        chapter(
            "Beginner: asking a table a question",
            "Choose columns, keep rows, sort them, take the first few, and count.",
            wb("sql", "1-7"),
            brain("sql", "sql_count", "sql_null", "sql_order", "sql_scalar"),
            of("predict", "predict-sql-count-null", "predict-sql-int-division", "predict-sql-null-compare",
               "predict-sql-limit-offset"),
            of("magnets", "magnet-sql-select-clause-order", "magnet-sql-create-insert-select"),
        ),
        chapter(
            "Building up: joins, groups and subqueries",
            "Two tables at once, NULLs on purpose, a query inside a query.",
            wb("sql", "8-18"),
            brain("sql", "sql_group", "sql_join", "sql_case", "sq_agg", "sq_sub", "sq_self", "sq_set", "sq_pat"),
            of("predict", "predict-sql-having", "predict-sql-left-join-count", "predict-sql-union",
               "predict-sql-like-case", "predict-sql-concat-null", "predict-sql-distinct-null", "predict-sql-avg-real"),
            of("magnets", "magnet-sql-group-having", "magnet-sql-join-on", "magnet-sql-cte-before-query"),
            concepts("sql", "sql-semantics", "databases-general"),
        ),
        chapter(
            "Ready for real data: windows, changes, transactions",
            "Ranks and running totals, then INSERT, UPDATE, DELETE and keeping them safe in a transaction.",
            wb("sql", "19-30"),
            brain("sql", "sql_window", "sq_cte", "sq_order", "sq_date", "sd_insert", "sd_update", "sd_delete",
                  "sd_upsert", "sd_constraint", "sd_txn", "sd_view", "sd_alter"),
            of("magnets", "magnet-sql-update-then-select", "magnet-sql-delete-between-counts", "magnet-sql-rollback",
               "magnet-sql-insert-select-copy", "magnet-sql-view-reads-live"),
            concepts("sql", "history-sql"),
        ),
    ),
)
