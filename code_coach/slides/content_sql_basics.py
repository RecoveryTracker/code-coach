"""SQL Basics: a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code`
through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample users/orders tables)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 10

DECK = Deck(
    id="sql-basics",
    title="SQL Basics",
    language="sql",
    blurb="Asking a database questions: SELECT, WHERE, ORDER BY, LIMIT, AS, DISTINCT, text functions and empty results.",
    slides=(
        Slide(
            title="Tables and SELECT",
            text="A database keeps data in tables of rows and columns. SELECT asks for some columns FROM a table. These slides use the sample users and orders tables from Code Coach's SQL mode.",
            code=r"""SELECT name, city FROM users;""",
            output="name    city\n------  ------\nAlex    Denver\nBailey  Austin\nCasey   Denver\nDevon   Boston\nErin    Austin",
            point="SELECT columns FROM table: the shape of every query.",
        ),
        Slide(
            title="SELECT * for every column",
            text="* means every column. It is handy for a first look at a table, but real code names the columns it needs, so adding a column later cannot break it.",
            code=r"""SELECT * FROM orders;""",
            output="id  user_id  item      price\n--  -------  --------  -----\n1   1        keyboard  45.0\n2   1        mouse     18.5\n3   2        monitor   180.0\n4   3        cable     7.25\n5   5        desk      220.0\n6   5        lamp      32.0",
            point="Use * to explore; name your columns in real queries.",
        ),
        Slide(
            title="WHERE filters rows",
            text="WHERE keeps only the rows for which its condition is true. The comparisons are =, <>, <, <=, > and >=. Note a single = for equality.",
            code=r"""SELECT name, age FROM users WHERE age >= 30;""",
            output="name   age\n-----  ---\nAlex   30\nCasey  41\nErin   35",
            point="WHERE picks rows; SELECT picks columns.",
        ),
        Slide(
            title="Text goes in single quotes",
            text="Text values are written in single quotes. Double quotes mean a column or table name in standard SQL, so 'Denver' and \"Denver\" are very different things.",
            code=r"""SELECT name FROM users WHERE city = 'Denver';""",
            output="name\n-----\nAlex\nCasey",
            point="'single quotes' for text values.",
        ),
        Slide(
            title="ORDER BY sorts",
            text="Without ORDER BY, rows come back in whatever order the database finds convenient. ORDER BY sorts ascending; add DESC for largest first.",
            code=r"""SELECT name, age FROM users ORDER BY age DESC;""",
            output="name    age\n------  ---\nCasey   41\nErin    35\nAlex    30\nBailey  24\nDevon   17",
            point="Need an order? Say so with ORDER BY: never rely on luck.",
        ),
        Slide(
            title="LIMIT: the top few",
            text="LIMIT n keeps only the first n rows. Combined with ORDER BY it answers 'top three' questions.",
            code=r"""SELECT item, price FROM orders
ORDER BY price DESC
LIMIT 3;""",
            output="item      price\n--------  -----\ndesk      220.0\nmonitor   180.0\nkeyboard  45.0",
            point="ORDER BY ... LIMIT n gives the top n.",
        ),
        Slide(
            title="Calculating with AS",
            text="A SELECT can compute new values from columns. AS gives the result a readable name, which becomes the column header.",
            code=r"""SELECT item, price * 2 AS doubled
FROM orders
WHERE id <= 2;""",
            output="item      doubled\n--------  -------\nkeyboard  90.0\nmouse     37.0",
            point="AS names a computed column.",
        ),
        Slide(
            title="DISTINCT removes repeats",
            text="DISTINCT drops duplicate rows from the result. Here five users live in only three cities.",
            code=r"""SELECT DISTINCT city FROM users ORDER BY city;""",
            output="city\n------\nAustin\nBoston\nDenver",
            point="DISTINCT: each different row once.",
        ),
        Slide(
            title="Text functions",
            text="SQL has functions for text, such as UPPER, LOWER and LENGTH. They run on each row's value.",
            code=r"""SELECT UPPER(name) AS shout, LENGTH(name) AS len
FROM users
WHERE id < 3;""",
            output="shout   len\n------  ---\nALEX    4\nBAILEY  6",
            point="Functions in SELECT transform each row's values.",
        ),
        Slide(
            title="Joining text with ||",
            text="|| glues text together in SQLite and PostgreSQL. Other databases use CONCAT, so check which yours speaks.",
            code=r"""SELECT name || ' from ' || city AS who
FROM users
WHERE age < 25
ORDER BY age;""",
            output="who\n------------------\nDevon from Boston\nBailey from Austin",
            point="|| joins text in SQLite and PostgreSQL.",
        ),
        Slide(
            title="The order of the clauses",
            text="The clauses must be written in this order: SELECT, FROM, WHERE, ORDER BY, LIMIT. The database filters first, then sorts, then cuts the list short.",
            code=r"""SELECT name
FROM users
WHERE active = 1
ORDER BY name
LIMIT 2;""",
            output="name\n------\nAlex\nBailey",
            point="SELECT, FROM, WHERE, ORDER BY, LIMIT: always in that order.",
        ),
        Slide(
            title="No rows is an answer",
            text="A query whose WHERE matches nothing is not an error. It returns zero rows, which the runner shows as (no rows).",
            code=r"""SELECT name FROM users WHERE age > 100;""",
            output="(no rows)",
            point="An empty result is a valid answer, not a failure.",
        ),
    ),
)
