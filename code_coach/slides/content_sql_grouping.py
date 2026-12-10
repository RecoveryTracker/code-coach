"""Counting and Grouping (SQL): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample tables)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 30

DECK = Deck(
    id="sql-grouping",
    title="Counting and Grouping",
    language="sql",
    blurb="COUNT, SUM, AVG, MIN and MAX, GROUP BY, HAVING versus WHERE, COUNT DISTINCT, GROUP_CONCAT and empty groups.",
    slides=(
        Slide(
            title="COUNT(*)",
            text="An aggregate function squeezes many rows into one value. COUNT(*) counts rows.",
            code=r"""SELECT COUNT(*) AS users FROM users;""",
            output="users\n-----\n5",
            point="Aggregates turn many rows into one answer.",
        ),
        Slide(
            title="COUNT(column) skips NULL",
            text="COUNT(*) counts rows, but COUNT(column) counts only the rows where that column is not NULL. Two users have no email.",
            code=r"""SELECT COUNT(*) AS total, COUNT(email) AS emails FROM users;""",
            output="total  emails\n-----  ------\n5      3",
            point="COUNT(col) ignores NULLs; COUNT(*) does not.",
        ),
        Slide(
            title="SUM and AVG",
            text="SUM adds a column up and AVG takes its mean. ROUND tidies a long decimal to a set number of places.",
            code=r"""SELECT SUM(price) AS total, ROUND(AVG(price), 2) AS average
FROM orders;""",
            output="total   average\n------  -------\n502.75  83.79",
            point="SUM, AVG, then ROUND for display.",
        ),
        Slide(
            title="MIN and MAX",
            text="MIN and MAX find the smallest and largest values. On text they use alphabetical order.",
            code=r"""SELECT MIN(age) AS youngest, MAX(age) AS oldest,
       MIN(name) AS first_name
FROM users;""",
            output="youngest  oldest  first_name\n--------  ------  ----------\n17        41      Alex",
            point="MIN and MAX work on numbers and on text.",
        ),
        Slide(
            title="GROUP BY",
            text="GROUP BY splits the rows into groups that share a value, then runs the aggregate once per group. One result row per city.",
            code=r"""SELECT city, COUNT(*) AS people
FROM users
GROUP BY city
ORDER BY city;""",
            output="city    people\n------  ------\nAustin  2\nBoston  1\nDenver  2",
            point="GROUP BY x: one output row per different x.",
        ),
        Slide(
            title="Totals per customer",
            text="Grouping the orders by user_id gives each customer's total. Sorting by the aggregate puts the biggest spender first.",
            code=r"""SELECT user_id, SUM(price) AS spent
FROM orders
GROUP BY user_id
ORDER BY spent DESC;""",
            output="user_id  spent\n-------  -----\n5        252.0\n2        180.0\n1        63.5\n3        7.25",
            point="GROUP BY plus SUM answers 'how much per ...?'",
        ),
        Slide(
            title="HAVING filters groups",
            text="WHERE cannot see aggregates, because it runs before grouping. HAVING runs after grouping, so it can filter on COUNT or SUM.",
            code=r"""SELECT user_id, COUNT(*) AS orders
FROM orders
GROUP BY user_id
HAVING COUNT(*) >= 2;""",
            output="user_id  orders\n-------  ------\n1        2\n5        2",
            point="WHERE filters rows; HAVING filters groups.",
        ),
        Slide(
            title="WHERE, then GROUP BY",
            text="WHERE throws rows out before they are grouped. Here only active users are averaged, so Casey does not count towards Denver.",
            code=r"""SELECT city, AVG(age) AS avg_age
FROM users
WHERE active = 1
GROUP BY city
ORDER BY city;""",
            output="city    avg_age\n------  -------\nAustin  29.5\nBoston  17.0\nDenver  30.0",
            point="Order of work: WHERE, GROUP BY, HAVING, ORDER BY.",
        ),
        Slide(
            title="COUNT(DISTINCT ...)",
            text="COUNT(DISTINCT column) counts the different values rather than the rows.",
            code=r"""SELECT COUNT(city) AS rows_with_city,
       COUNT(DISTINCT city) AS cities
FROM users;""",
            output="rows_with_city  cities\n--------------  ------\n5               3",
            point="COUNT(DISTINCT x) counts different values.",
        ),
        Slide(
            title="GROUP_CONCAT lists a group",
            text="GROUP_CONCAT joins a group's values into one piece of text. PostgreSQL calls it string_agg.",
            code=r"""SELECT city, GROUP_CONCAT(name, ', ') AS names
FROM users
GROUP BY city
ORDER BY city;""",
            output="city    names\n------  ------------\nAustin  Bailey, Erin\nBoston  Devon\nDenver  Alex, Casey",
            point="GROUP_CONCAT (string_agg in PostgreSQL) lists each group.",
        ),
        Slide(
            title="Select only grouped columns",
            text="In a grouped query, every selected column should be grouped or aggregated. Most databases refuse a bare name column here; SQLite quietly picks one row's value, which is a trap.",
            code=r"""SELECT city, MAX(age) AS oldest
FROM users
GROUP BY city
ORDER BY city;""",
            output="city    oldest\n------  ------\nAustin  35\nBoston  17\nDenver  41",
            point="Every selected column: in GROUP BY or inside an aggregate.",
        ),
        Slide(
            title="Aggregates over nothing",
            text="With no rows to look at, COUNT gives 0 but SUM gives NULL, not 0. Wrap SUM in COALESCE when a zero is what you want.",
            code=r"""SELECT COUNT(*) AS n, SUM(price) AS total,
       COALESCE(SUM(price), 0) AS safe
FROM orders
WHERE price > 1000;""",
            output="n  total  safe\n-  -----  ----\n0  NULL   0",
            point="SUM of no rows is NULL: COALESCE(SUM(x), 0).",
        ),
    ),
)
