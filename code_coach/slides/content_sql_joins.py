"""Joins (SQL): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each `code`
through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample tables)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 40

DECK = Deck(
    id="sql-joins",
    title="Joins",
    language="sql",
    blurb="Combining tables: JOIN ... ON, aliases, inner versus LEFT joins, finding what is missing, joins with GROUP BY, "
    "self joins, three-way joins and duplicate rows.",
    slides=(
        Slide(
            title="Why tables are joined",
            text="Each order stores only a user_id, not the user's name. That avoids copying names everywhere. A JOIN matches rows across tables to put the two back together.",
            code=r"""SELECT users.name, orders.item
FROM orders
JOIN users ON users.id = orders.user_id
ORDER BY orders.id;""",
            output="name    item\n------  --------\nAlex    keyboard\nAlex    mouse\nBailey  monitor\nCasey   cable\nErin    desk\nErin    lamp",
            point="JOIN ... ON says which rows belong together.",
        ),
        Slide(
            title="Short table aliases",
            text="Giving each table a short alias keeps a join readable. Prefix each column with its table's alias so it is clear where it comes from.",
            code=r"""SELECT u.name, o.item, o.price
FROM orders AS o
JOIN users AS u ON u.id = o.user_id
WHERE o.price > 100;""",
            output="name    item     price\n------  -------  -----\nBailey  monitor  180.0\nErin    desk     220.0",
            point="Alias tables and prefix every column in a join.",
        ),
        Slide(
            title="Inner joins drop the unmatched",
            text="A plain JOIN keeps only rows that match on both sides. Devon has no orders, so Devon disappears from the result.",
            code=r"""SELECT DISTINCT u.name
FROM users u
JOIN orders o ON o.user_id = u.id
ORDER BY u.name;""",
            output="name\n------\nAlex\nBailey\nCasey\nErin",
            point="JOIN = INNER JOIN: no match, no row.",
        ),
        Slide(
            title="LEFT JOIN keeps everyone",
            text="LEFT JOIN keeps every row of the left-hand table. Where there is no match, the right-hand columns are filled with NULL.",
            code=r"""SELECT u.name, o.item
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.city = 'Boston';""",
            output="name   item\n-----  ----\nDevon  NULL",
            point="LEFT JOIN: all left rows, NULLs where nothing matched.",
        ),
        Slide(
            title="Finding what is missing",
            text="LEFT JOIN plus IS NULL on the right side finds rows with no partner: here, users who have never ordered.",
            code=r"""SELECT u.name
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;""",
            output="name\n-----\nDevon",
            point="LEFT JOIN ... WHERE right.id IS NULL finds the unmatched.",
        ),
        Slide(
            title="Joining, then grouping",
            text="Join first, then group to get a summary per person. A LEFT JOIN keeps people with no orders; COALESCE shows their total as 0.",
            code=r"""SELECT u.name, COUNT(o.id) AS orders,
       COALESCE(SUM(o.price), 0) AS spent
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id
ORDER BY spent DESC;""",
            output="name    orders  spent\n------  ------  -----\nErin    2       252.0\nBailey  1       180.0\nAlex    2       63.5\nCasey   1       7.25\nDevon   0       0",
            point="LEFT JOIN + GROUP BY: a summary row for everyone.",
        ),
        Slide(
            title="COUNT(*) in a LEFT JOIN",
            text="Devon's LEFT JOIN row exists, just full of NULLs, so COUNT(*) counts it as 1. Count a column from the right table instead.",
            code=r"""SELECT u.name, COUNT(*) AS star_count, COUNT(o.id) AS id_count
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.name = 'Devon'
GROUP BY u.id;""",
            output="name   star_count  id_count\n-----  ----------  --------\nDevon  1           0",
            point="After a LEFT JOIN, count the right table's id, not *.",
        ),
        Slide(
            title="ON versus WHERE",
            text="In a LEFT JOIN, a condition in ON only decides what counts as a match, and every left row survives. The same condition in WHERE would throw away the unmatched rows.",
            code=r"""SELECT u.name, o.item
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.price > 100
ORDER BY u.id;""",
            output="name    item\n------  -------\nAlex    NULL\nBailey  monitor\nCasey   NULL\nDevon   NULL\nErin    desk",
            point="Filter the right table in ON to keep a LEFT JOIN's rows.",
        ),
        Slide(
            title="Forgetting the ON",
            text="Listing two tables with no join condition pairs every row with every row. Five users times six orders makes thirty rows of nonsense.",
            code=r"""SELECT COUNT(*) AS pairs FROM users, orders;""",
            output="pairs\n-----\n30",
            point="A join without a condition multiplies the rows.",
        ),
        Slide(
            title="Self joins",
            text="A table can be joined to itself under two aliases. Here: pairs of users who live in the same city. a.id < b.id lists each pair once.",
            code=r"""SELECT a.name, b.name AS same_city
FROM users a
JOIN users b ON a.city = b.city AND a.id < b.id
ORDER BY a.name;""",
            output="name    same_city\n------  ---------\nAlex    Casey\nBailey  Erin",
            point="A self join compares rows of one table with each other.",
        ),
        Slide(
            title="Three tables",
            text="Joins chain: each JOIN adds one more table. A small WITH ... VALUES list acts as a third table here, mapping cities to states.",
            code=r"""WITH states(city, state) AS (
  VALUES ('Denver', 'CO'), ('Austin', 'TX'), ('Boston', 'MA'))
SELECT o.item, u.name, s.state
FROM orders o
JOIN users u ON u.id = o.user_id
JOIN states s ON s.city = u.city
WHERE o.price > 40
ORDER BY o.price;""",
            output="item      name    state\n--------  ------  -----\nkeyboard  Alex    CO\nmonitor   Bailey  TX\ndesk      Erin    TX",
            point="Each JOIN adds a table; each needs its own ON.",
        ),
        Slide(
            title="Joins can repeat rows",
            text="Joining to orders repeats a user once per matching order, so Erin appears twice. To ask 'who has such an order?', use EXISTS, which never repeats.",
            code=r"""SELECT u.name FROM users u
JOIN orders o ON o.user_id = u.id
WHERE o.price > 30 ORDER BY u.name;
SELECT name FROM users u
WHERE EXISTS (SELECT 1 FROM orders o
              WHERE o.user_id = u.id AND o.price > 30)
ORDER BY name;""",
            output="name\n------\nAlex\nBailey\nErin\nErin\n\nname\n------\nAlex\nBailey\nErin",
            point="To filter by a related table, EXISTS avoids duplicates.",
        ),
    ),
)
