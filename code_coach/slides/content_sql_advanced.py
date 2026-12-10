"""Advanced Queries (SQL): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample tables)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 60

DECK = Deck(
    id="sql-advanced",
    title="Advanced Queries",
    language="sql",
    blurb="Subqueries, WITH (CTEs), window functions (ROW_NUMBER, PARTITION BY, running totals, LAG), UNION, recursive "
    "queries, indexes and SQL injection.",
    slides=(
        Slide(
            title="A subquery as a value",
            text="A query in brackets can stand in for a value. Here the inner query works out the average age, and the outer one compares every user with it.",
            code=r"""SELECT name, age FROM users
WHERE age > (SELECT AVG(age) FROM users);""",
            output="name   age\n-----  ---\nAlex   30\nCasey  41\nErin   35",
            point="A bracketed SELECT can be used like a value.",
        ),
        Slide(
            title="IN with a subquery",
            text="A subquery can also produce a list for IN. Here: users who have placed any order over 100.",
            code=r"""SELECT name FROM users
WHERE id IN (SELECT user_id FROM orders WHERE price > 100);""",
            output="name\n------\nBailey\nErin",
            point="WHERE x IN (SELECT ...) filters by another table.",
        ),
        Slide(
            title="WITH names a step",
            text="WITH (a common table expression, or CTE) gives a subquery a name, so a complex query reads top to bottom as a series of steps.",
            code=r"""WITH spend AS (
  SELECT user_id, SUM(price) AS total FROM orders GROUP BY user_id
)
SELECT u.name, s.total
FROM spend s JOIN users u ON u.id = s.user_id
WHERE s.total > 50
ORDER BY s.total DESC;""",
            output="name    total\n------  -----\nErin    252.0\nBailey  180.0\nAlex    63.5",
            point="Use WITH to break a big query into named steps.",
        ),
        Slide(
            title="Window functions",
            text="A window function computes across rows without collapsing them as GROUP BY does. ROW_NUMBER numbers the rows in the order given in OVER.",
            code=r"""SELECT name, age,
       ROW_NUMBER() OVER (ORDER BY age DESC) AS pos
FROM users
ORDER BY pos;""",
            output="name    age  pos\n------  ---  ---\nCasey   41   1\nErin    35   2\nAlex    30   3\nBailey  24   4\nDevon   17   5",
            point="Window functions add a value to each row; no rows are lost.",
        ),
        Slide(
            title="Top one per group",
            text="PARTITION BY restarts the window for each group. Number the users within each city by age, then keep number 1: the oldest in each city.",
            code=r"""SELECT city, name, age FROM (
  SELECT city, name, age,
         ROW_NUMBER() OVER (PARTITION BY city ORDER BY age DESC) AS n
  FROM users
)
WHERE n = 1
ORDER BY city;""",
            output="city    name   age\n------  -----  ---\nAustin  Erin   35\nBoston  Devon  17\nDenver  Casey  41",
            point="ROW_NUMBER() OVER (PARTITION BY g ...) = 1: top per group.",
        ),
        Slide(
            title="Running totals",
            text="SUM over an ordered window adds up everything so far, giving a running total on every row.",
            code=r"""SELECT id, price,
       SUM(price) OVER (ORDER BY id) AS running
FROM orders
WHERE user_id IN (1, 5);""",
            output="id  price  running\n--  -----  -------\n1   45.0   45.0\n2   18.5   63.5\n5   220.0  283.5\n6   32.0   315.5",
            point="SUM(x) OVER (ORDER BY ...) is a running total.",
        ),
        Slide(
            title="Comparing with the group",
            text="An aggregate as a window function puts the group's value next to every row, so each person can be compared with their city's average.",
            code=r"""SELECT name, city, age,
       AVG(age) OVER (PARTITION BY city) AS city_avg
FROM users
ORDER BY id;""",
            output="name    city    age  city_avg\n------  ------  ---  --------\nAlex    Denver  30   35.5\nBailey  Austin  24   29.5\nCasey   Denver  41   35.5\nDevon   Boston  17   17.0\nErin    Austin  35   29.5",
            point="AVG(x) OVER (PARTITION BY g): the group's value on each row.",
        ),
        Slide(
            title="LAG looks back a row",
            text="LAG reads a value from the previous row in the window, which makes change-since-last-time easy. The first row has nothing before it, so it gets NULL.",
            code=r"""SELECT id, price,
       price - LAG(price) OVER (ORDER BY id) AS change
FROM orders
WHERE id <= 3;""",
            output="id  price  change\n--  -----  ------\n1   45.0   NULL\n2   18.5   -26.5\n3   180.0  161.5",
            point="LAG and LEAD reach the previous and next rows.",
        ),
        Slide(
            title="UNION stacks results",
            text="UNION puts the rows of two queries one after the other and removes duplicates. UNION ALL keeps duplicates and is faster.",
            code=r"""SELECT city FROM users
UNION
SELECT 'Seattle'
ORDER BY city;""",
            output="city\n-------\nAustin\nBoston\nDenver\nSeattle",
            point="UNION removes duplicates; UNION ALL keeps them.",
        ),
        Slide(
            title="Recursive queries",
            text="WITH RECURSIVE builds rows from earlier rows until a condition stops it. It walks trees and generates sequences, such as these numbers and their squares.",
            code=r"""WITH RECURSIVE n(x) AS (
  SELECT 1
  UNION ALL
  SELECT x + 1 FROM n WHERE x < 5
)
SELECT x, x * x AS sq FROM n;""",
            output="x  sq\n-  --\n1  1\n2  4\n3  9\n4  16\n5  25",
            point="WITH RECURSIVE: a starting row plus a rule for the next.",
        ),
        Slide(
            title="Indexes speed up lookups",
            text="Without an index, finding a user's orders means reading every row. An index is a sorted lookup on a column, like a book's index. It speeds reads but slows writes a little.",
            code=r"""CREATE INDEX idx_orders_user ON orders(user_id);
SELECT COUNT(*) AS n FROM orders WHERE user_id = 5;""",
            output="-1 row(s) affected.\n\nn\n-\n2",
            point="Index the columns you search and join on.",
        ),
        Slide(
            title="SQL injection",
            text="Gluing user input into SQL text lets the input rewrite the query. Typing ' OR '1'='1 as a name turns a lookup into 'every user'. Always pass values as parameters.",
            code=r"""-- built from the 'name' input: ' OR '1'='1
SELECT name FROM users WHERE name = '' OR '1'='1';""",
            output="name\n------\nAlex\nBailey\nCasey\nDevon\nErin",
            point="Never build SQL by joining strings: use ? placeholders.",
        ),
    ),
)
