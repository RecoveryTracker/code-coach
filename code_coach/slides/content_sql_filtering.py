"""Filtering and NULL (SQL): a passive deck. Every `output` was worked out by hand and tests/test_slides.py runs
each `code` through the app's own SQL runner (code_coach/sql_runner.py: a fresh copy of the sample tables)."""

from __future__ import annotations

from . import Deck, Slide

#: Where the deck sits in the picker (lower is earlier).
ORDER = 20

DECK = Deck(
    id="sql-filtering",
    title="Filtering and NULL",
    language="sql",
    blurb="AND, OR and brackets, IN, BETWEEN, LIKE, the rules of NULL, COALESCE, CASE, and case-sensitive text.",
    slides=(
        Slide(
            title="AND",
            text="AND keeps a row only when both conditions are true.",
            code=r"""SELECT name FROM users WHERE city = 'Austin' AND age > 30;""",
            output="name\n----\nErin",
            point="AND narrows: every condition must hold.",
        ),
        Slide(
            title="OR needs brackets",
            text="OR keeps a row when either condition is true. AND binds tighter than OR, so wrap OR in brackets whenever you mix the two.",
            code=r"""SELECT name FROM users
WHERE (city = 'Denver' OR city = 'Boston')
  AND active = 1;""",
            output="name\n-----\nAlex\nDevon",
            point="Mixing AND with OR? Add brackets.",
        ),
        Slide(
            title="IN a list",
            text="IN checks a value against a list. It is shorter and clearer than a chain of ORs.",
            code=r"""SELECT name FROM users
WHERE city IN ('Austin', 'Boston')
ORDER BY name;""",
            output="name\n------\nBailey\nDevon\nErin",
            point="x IN (a, b, c) replaces x = a OR x = b OR x = c.",
        ),
        Slide(
            title="BETWEEN includes both ends",
            text="BETWEEN low AND high is the same as >= low AND <= high. Both ends are included.",
            code=r"""SELECT item, price FROM orders
WHERE price BETWEEN 10 AND 50
ORDER BY price;""",
            output="item      price\n--------  -----\nmouse     18.5\nlamp      32.0\nkeyboard  45.0",
            point="BETWEEN is inclusive at both ends.",
        ),
        Slide(
            title="LIKE patterns",
            text="LIKE matches text against a pattern: % stands for any run of characters and _ for exactly one. '_a%' means 'second letter is a'.",
            code=r"""SELECT name FROM users WHERE name LIKE '_a%';""",
            output="name\n------\nBailey\nCasey",
            point="% = any characters, _ = exactly one character.",
        ),
        Slide(
            title="NULL means unknown",
            text="NULL marks a missing value. Nothing is ever equal to NULL, not even NULL, so = NULL matches nothing. Use IS NULL instead.",
            code=r"""SELECT name FROM users WHERE email = NULL;
SELECT name FROM users WHERE email IS NULL;""",
            output="(no rows)\n\nname\n------\nBailey\nErin",
            point="Test for missing values with IS NULL, never = NULL.",
        ),
        Slide(
            title="NULL hides from comparisons",
            text="A comparison with NULL is neither true nor false but unknown, and WHERE drops unknown rows. So 'not equal to Alex's email' quietly skips everyone with no email.",
            code=r"""SELECT name FROM users
WHERE email <> 'alex@example.com';""",
            output="name\n-----\nCasey\nDevon",
            point="Rows with NULL drop out of = and <> tests alike.",
        ),
        Slide(
            title="COALESCE fills gaps",
            text="COALESCE returns its first argument that is not NULL. It is the usual way to show a default in place of a missing value.",
            code=r"""SELECT name, COALESCE(email, '(none)') AS email
FROM users
WHERE city = 'Austin';""",
            output="name    email\n------  ------\nBailey  (none)\nErin    (none)",
            point="COALESCE(x, default) replaces NULL with a default.",
        ),
        Slide(
            title="CASE: if inside a query",
            text="CASE picks a value by testing conditions in order, like an if/else chain. The first true WHEN wins, and ELSE covers the rest.",
            code=r"""SELECT name,
  CASE WHEN age < 18 THEN 'under 18'
       WHEN age < 35 THEN '18-34'
       ELSE '35+' END AS band
FROM users
ORDER BY age;""",
            output="name    band\n------  --------\nDevon   under 18\nBailey  18-34\nAlex    18-34\nErin    35+\nCasey   35+",
            point="CASE WHEN ... THEN ... ELSE ... END labels rows.",
        ),
        Slide(
            title="Booleans are 0 and 1",
            text="SQLite has no separate true/false type: true is 1 and false is 0. A column such as active can be used as a condition directly.",
            code=r"""SELECT name, active FROM users WHERE NOT active;""",
            output="name   active\n-----  ------\nCasey  0",
            point="In SQLite, WHERE active means WHERE active <> 0.",
        ),
        Slide(
            title="Text comparison and case",
            text="= on text compares exactly, upper and lower case included. COLLATE NOCASE makes one comparison ignore case. (LIKE already ignores case for plain letters in SQLite.)",
            code=r"""SELECT name FROM users WHERE name = 'alex';
SELECT name FROM users WHERE name = 'alex' COLLATE NOCASE;""",
            output="(no rows)\n\nname\n----\nAlex",
            point="Text = is case-sensitive unless you ask otherwise.",
        ),
        Slide(
            title="Filtering on a calculation",
            text="WHERE can test computed values, not just columns. Here: which orders would cost under 20 after a 10% discount?",
            code=r"""SELECT item, price FROM orders
WHERE price * 0.9 < 20;""",
            output="item   price\n-----  -----\nmouse  18.5\ncable  7.25",
            point="Any expression can go in WHERE.",
        ),
    ),
)
