"""Changing Data (SQL): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs each
`code` through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample tables every run, so
no slide's changes leak into the next)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 50

DECK = Deck(
    id="sql-changing",
    title="Changing Data",
    language="sql",
    blurb="INSERT, UPDATE and DELETE safely, RETURNING, upserts, transactions, CREATE TABLE with constraints, and "
    "saving a query's result as a table.",
    slides=(
        Slide(
            title="INSERT a row",
            text="INSERT adds rows. Name the columns you are filling; the rest get their defaults, such as a new id and active = 1. The runner reports how many rows changed.",
            code=r"""INSERT INTO users (name, city, age) VALUES ('Fran', 'Denver', 28);
SELECT id, name, active FROM users WHERE name = 'Fran';""",
            output="1 row(s) affected.\n\nid  name  active\n--  ----  ------\n6   Fran  1",
            point="Always list the columns in an INSERT.",
        ),
        Slide(
            title="Several rows at once",
            text="One INSERT can add many rows, one bracketed group per row. It is faster and all-or-nothing.",
            code=r"""INSERT INTO orders (user_id, item, price)
VALUES (4, 'pen', 2.5), (4, 'ink', 6);
SELECT item, price FROM orders WHERE user_id = 4;""",
            output="2 row(s) affected.\n\nitem  price\n----  -----\npen   2.5\nink   6.0",
            point="VALUES (...), (...) inserts many rows in one statement.",
        ),
        Slide(
            title="RETURNING",
            text="RETURNING hands back columns of the rows just written, such as the id the database chose. It saves a second query.",
            code=r"""INSERT INTO users (name, city, age)
VALUES ('Gus', 'Boston', 52)
RETURNING id, name;""",
            output="id  name\n--  ----\n6   Gus",
            point="INSERT ... RETURNING id gets the new id back at once.",
        ),
        Slide(
            title="UPDATE with WHERE",
            text="UPDATE changes columns in existing rows. The WHERE decides which rows; here only Alex moves.",
            code=r"""UPDATE users SET city = 'Austin' WHERE name = 'Alex';
SELECT name FROM users WHERE city = 'Austin' ORDER BY name;""",
            output="1 row(s) affected.\n\nname\n------\nAlex\nBailey\nErin",
            point="UPDATE table SET col = value WHERE which-rows.",
        ),
        Slide(
            title="UPDATE without WHERE",
            text="Leave out the WHERE and the change hits every row in the table. This is one of the most common serious mistakes in SQL.",
            code=r"""UPDATE users SET active = 0;
SELECT COUNT(*) AS still_active FROM users WHERE active = 1;""",
            output="5 row(s) affected.\n\nstill_active\n------------\n0",
            point="No WHERE means every row. Read UPDATEs twice.",
        ),
        Slide(
            title="Updating from the old value",
            text="The new value can be computed from the old one: price = price * 1.1 raises a price by 10%.",
            code=r"""UPDATE orders SET price = price * 1.1 WHERE item = 'mouse';
SELECT item, ROUND(price, 2) AS price FROM orders WHERE item = 'mouse';""",
            output="1 row(s) affected.\n\nitem   price\n-----  -----\nmouse  20.35",
            point="SET col = col + ... updates relative to the current value.",
        ),
        Slide(
            title="DELETE",
            text="DELETE removes the rows that match its WHERE. Without a WHERE it empties the table.",
            code=r"""DELETE FROM orders WHERE price < 10;
SELECT COUNT(*) AS remaining FROM orders;""",
            output="1 row(s) affected.\n\nremaining\n---------\n5",
            point="DELETE FROM t WHERE ...: and never forget the WHERE.",
        ),
        Slide(
            title="Look before you change",
            text="A safe habit: run a SELECT with the same WHERE first. If it finds the rows you expect, swap SELECT for UPDATE or DELETE.",
            code=r"""SELECT COUNT(*) AS n FROM users WHERE active = 0;
DELETE FROM users WHERE active = 0;""",
            output="n\n-\n1\n\n1 row(s) affected.",
            point="SELECT with the WHERE first; change data second.",
        ),
        Slide(
            title="Upsert: insert or update",
            text="ON CONFLICT says what to do when an insert would duplicate a unique key. DO UPDATE turns it into an update; excluded means the values you tried to insert.",
            code=r"""INSERT INTO users (id, name, city, age)
VALUES (2, 'Bailey', 'Denver', 25)
ON CONFLICT(id) DO UPDATE SET city = excluded.city, age = excluded.age;
SELECT name, city, age FROM users WHERE id = 2;""",
            output="1 row(s) affected.\n\nname    city    age\n------  ------  ---\nBailey  Denver  25",
            point="INSERT ... ON CONFLICT DO UPDATE: one statement, no race.",
        ),
        Slide(
            title="Transactions",
            text="BEGIN starts a transaction; ROLLBACK undoes everything since, and COMMIT keeps it. Statements like these do not count rows, so the runner shows -1 for them.",
            code=r"""BEGIN;
UPDATE orders SET price = 0;
ROLLBACK;
SELECT SUM(price) AS total FROM orders;""",
            output="-1 row(s) affected.\n\n6 row(s) affected.\n\n-1 row(s) affected.\n\ntotal\n------\n502.75",
            point="Group changes in a transaction: all happen, or none do.",
        ),
        Slide(
            title="CREATE TABLE",
            text="CREATE TABLE names the columns and their types. Constraints guard the data: PRIMARY KEY is a unique id, NOT NULL forbids missing values, and UNIQUE forbids repeats.",
            code=r"""CREATE TABLE tags (
  id    INTEGER PRIMARY KEY,
  label TEXT NOT NULL UNIQUE
);
INSERT INTO tags (label) VALUES ('new'), ('sale');
SELECT * FROM tags;""",
            output="-1 row(s) affected.\n\n2 row(s) affected.\n\nid  label\n--  -----\n1   new\n2   sale",
            point="Constraints make the database reject bad data for you.",
        ),
        Slide(
            title="Saving a query as a table",
            text="CREATE TABLE ... AS SELECT stores a query's result as a new table, handy for snapshots and reports.",
            code=r"""CREATE TABLE vip AS
  SELECT user_id, SUM(price) AS spent
  FROM orders GROUP BY user_id HAVING spent > 100;
SELECT * FROM vip;""",
            output="-1 row(s) affected.\n\nuser_id  spent\n-------  -----\n2        180.0\n5        252.0",
            point="CREATE TABLE ... AS SELECT saves a result.",
        ),
    ),
)
