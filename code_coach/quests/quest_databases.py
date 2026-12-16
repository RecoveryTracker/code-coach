"""Databases: past SELECT - designing tables, changing data safely, PostgreSQL, and real investigations."""

from code_coach.quests import Quest, brain, chapter, concepts, of, wb

ORDER = 104

QUEST = Quest(
    id="databases",
    title="Databases",
    goal="Design a table that refuses bad data, change rows safely inside a transaction, and explain a database "
         "the way an interview asks.",
    blurb="The step after SQL from zero: constraints, views and ALTER TABLE, then UPDATE, DELETE, upsert and "
          "transactions you can roll back, then PostgreSQL's own features and the Case files.",
    after="Next: the Web Lab's SQL injection challenges, and Back-end and scripting.",
    chapters=(
        chapter(
            "Designing tables",
            "Keys, NOT NULL, UNIQUE and CHECK; views; changing a table that already has data.",
            brain("sql", "sd_constraint", "sd_insert", "sd_alter", "sd_view"),
            of("magnets", "magnet-sql-create-insert-select", "magnet-sql-view-reads-live"),
            concepts("sql", "databases-general", "sql-semantics"),
        ),
        chapter(
            "Changing data safely",
            "UPDATE and DELETE with the right WHERE, upserts, transactions and rollback - and SQLite from Python.",
            brain("sql", "sd_update", "sd_delete", "sd_upsert", "sd_txn"),
            of("magnets", "magnet-sql-rollback", "magnet-sql-update-then-select", "magnet-sql-delete-between-counts",
               "magnet-sql-insert-select-copy"),
            wb("python", "sqlite-memory"),
        ),
        chapter(
            "PostgreSQL and real investigations",
            "Casts, ILIKE, generate_series, arrays, JSONB, RETURNING and windows; then solve the Case files.",
            wb("postgresql", "1-7"),
            brain("sql", "sql_window", "sq_cte"),
            of("cases", "case-library", "case-trophy", "case-deliveries", "case-receipts", "case-arcade"),
            concepts("sql", "history-sql"),
        ),
    ),
)
