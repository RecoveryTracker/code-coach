"""Styles mode: "Explain the code" (code_coach/explain_web.py) and the family hints.

The explanations say what the code MEANS and must never answer the quiz, so besides covering every piece of every
quiz, these tests hold them to saying nothing about the answer: the expected value never appears, and the parser
questions get no claim about how the parser repairs markup.
"""

from __future__ import annotations

import re
import unittest

from code_coach import css
from code_coach.explain_web import ELEMENTS, PROPERTIES, css_rows, explain_web, html_rows


def all_rows(q) -> list[dict]:
    e = explain_web(q.html, q.css)
    return e["html"] + e["css"]


class Coverage(unittest.TestCase):
    def test_every_tag_text_rule_and_declaration_gets_a_row(self):
        for q in css.quizzes():
            with self.subTest(q.id):
                e = explain_web(q.html, q.css)
                tags = re.findall(r"<[^>]+>", q.html)
                self.assertEqual([r["source"] for r in e["html"] if r["source"].startswith("<")], tags)
                rules = re.findall(r"([^{}]+)\{([^{}]*)\}", q.css)
                self.assertEqual(sum(1 for r in e["css"] if r["depth"] == 0), len(rules))
                decls = sum(len([d for d in body.split(";") if ":" in d]) for _, body in rules)
                self.assertEqual(sum(1 for r in e["css"] if r["depth"] == 1), decls)

    def test_every_tag_and_property_the_quizzes_use_has_a_meaning(self):
        for q in css.quizzes():
            for tag in re.findall(r"<([A-Za-z][A-Za-z0-9]*)", q.html):
                self.assertIn(tag.lower(), ELEMENTS, f"{q.id}: <{tag}> has no meaning written")
            for prop in re.findall(r"([a-z-]+)\s*:\s*[^;{}]+;?", q.css + " " + " ".join(
                    re.findall(r'style="([^"]*)"', q.html))):
                if prop in ("where",):
                    continue
                self.assertIn(prop, PROPERTIES, f"{q.id}: {prop} has no meaning written")

    def test_nesting_follows_the_tags_as_written(self):
        rows = html_rows('<div><p id="t">a</p></div>')
        self.assertEqual([r["depth"] for r in rows], [0, 1, 2, 1, 0])
        # A void element opens no level.
        rows = html_rows('<div><input type="text"><b>x</b></div>')
        self.assertEqual([r["depth"] for r in rows], [0, 1, 1, 2, 1, 0])

    def test_odd_input_never_raises(self):
        for code in ["", "<", "<<>>", "<div", "</p>", "text only", "<a href='x'>", "<p class>x</p>" * 50]:
            html_rows(code)
        for code in ["", "{", "}", "a {", "a { b }", "a { : ; }", ".x { color: }"]:
            css_rows(code)


class SaysNothingAboutTheAnswer(unittest.TestCase):
    def test_the_expected_value_never_appears(self):
        for q in css.quizzes():
            text = " ".join(r["text"] for r in all_rows(q))
            with self.subTest(q.id):
                # Only the computed spellings: "rgb(...)", "28px"... A value the
                # author wrote in the code (200px) is fine to repeat.
                if q.expect not in q.html + q.css:
                    self.assertNotIn(q.expect, text)

    def test_parser_questions_get_no_claim_about_repairs(self):
        repairs = re.compile(r"\b(parser|ignor|auto|implicit|moved?|closes? it|repair|fix)", re.I)
        for q in css.quizzes():
            if css.HINTS and q.family == "What the parser built":
                with self.subTest(q.id):
                    for r in all_rows(q):
                        self.assertIsNone(repairs.search(r["text"]), r)

    def test_where_is_not_said_to_have_no_weight(self):
        text = " ".join(r["text"] for r in css_rows(":where(#t) { color: red; }"))
        self.assertNotRegex(text, r"weight|specific")


class Hints(unittest.TestCase):
    def test_every_family_has_a_hint(self):
        for family in css.css_families():
            self.assertTrue(css.HINTS.get(family), family)

    def test_no_hint_names_a_quiz_answer(self):
        for q in css.quizzes():
            with self.subTest(q.id):
                self.assertNotIn(q.expect, css.HINTS[q.family])


class TypeItDrills(unittest.TestCase):
    """Type it is not a quiz, so its rows may say what the code does; they must still cover all of it."""

    def test_every_drill_gets_a_row_for_every_tag_rule_and_declaration(self):
        from code_coach.explain_web import explain_drill
        from code_coach.markup import drills

        for d in drills():
            with self.subTest(d.id):
                e = explain_drill(d.code)
                sources = " ".join(r["source"] for r in e["rows"])
                if e["kind"] == "HTML":
                    for tag in re.findall(r"<[!/]?[A-Za-z][^>]*>", d.code):
                        self.assertIn(" ".join(tag.split()), " ".join(sources.split()))
                else:
                    for prop in re.findall(r"^\s*([-a-z]+)\s*:", d.code, re.M):
                        self.assertIn(prop + ":", sources)
                for r in e["rows"]:
                    self.assertNotIn("an attribute of the element", r["text"], r)
                    self.assertNotRegex(r["text"], r"^Sets the [-a-z]+ property", r)

    def test_nested_media_rules_are_read(self):
        rows = css_rows("@media (min-width: 600px) { .g { gap: 1px; } }")
        self.assertEqual([r["depth"] for r in rows], [0, 1, 2])
        self.assertIn("600px", rows[0]["text"])
