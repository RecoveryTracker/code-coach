"""Quests: every objective is a real thing in the app, and its done mark is read from what that mode records.

The store is the test sandbox (tests/__init__.py, conftest gives a fresh one per test), so recording progress here
never touches the real files.
"""

from __future__ import annotations

import unittest

from code_coach import brain, quests, weblab
from code_coach.progress.store import active_store
from code_coach.quests import KIND_NAMES, LANGUAGE_KINDS, MODES, Objective, name_of


class ContentTests(unittest.TestCase):
    def test_every_quest_module_loads(self):
        quests.quests()
        self.assertEqual(quests.LOAD_ERRORS, {})
        self.assertTrue({"bugbounty", "python", "javascript"} <= {q.id for q in quests.quests()})

    def test_every_objective_exists(self):
        for q in quests.quests():
            for ch in q.chapters:
                for o in ch.objectives:
                    with self.subTest(quest=q.id, objective=o):
                        self.assertIn(o.kind, MODES)
                        self.assertIn(o.kind, KIND_NAMES)
                        self.assertEqual(bool(o.language), o.kind in LANGUAGE_KINDS)
                        self.assertIsNotNone(name_of(o), "no such item in that mode (and language)")

    def test_shape(self):
        ids = [q.id for q in quests.quests()]
        self.assertEqual(len(ids), len(set(ids)))
        for q in quests.quests():
            with self.subTest(quest=q.id):
                self.assertGreaterEqual(len(q.chapters), 2)
                seen = [o for ch in q.chapters for o in ch.objectives]
                self.assertEqual(len(seen), len(set(seen)), "an objective appears twice in one quest")
                for ch in q.chapters:
                    self.assertTrue(ch.objectives, ch.name)
                    self.assertTrue(ch.name and ch.blurb)
                self.assertTrue(q.title and q.goal and q.blurb)

    def test_a_page_range_is_the_workbooks_own_numbering(self):
        got = quests.wb("python", "1-3")
        pages = quests._workbook_pages("python")
        self.assertEqual([pages[o.id]["number"] for o in got], [1, 2, 3])
        self.assertEqual(got[0].id, "printing")  # page 1 of the Python book, by hand
        self.assertEqual(name_of(got[0]), "p.1: " + pages["printing"]["name"])

    def test_the_bug_bounty_quest_covers_every_web_lab_challenge(self):
        bb = quests.quest("bugbounty")
        found = {o.id for ch in bb.chapters for o in ch.objectives if o.kind == "weblab"}
        self.assertEqual(found, set(weblab.BY_ID))
        self.assertIn("Hacker101", bb.after)

    def test_every_mode_is_a_real_tab(self):
        import re
        from pathlib import Path

        bar = (Path(__file__).resolve().parent.parent / "web" / "src" / "components" / "ModeBar.tsx").read_text(
            encoding="utf-8")
        block = bar.split("export const MODES = [", 1)[1].split("] as const", 1)[0]
        tabs = set(re.findall(r'^\s+id:\s*"([a-z]+)"', block, flags=re.M))
        self.assertLessEqual(set(MODES.values()), tabs)


class ProgressTests(unittest.TestCase):
    def _quest(self, log, qid):
        return next(q for q in log["quests"] if q["id"] == qid)

    def test_a_fresh_profile_starts_at_the_first_objective(self):
        log = quests.log(active_store().load())
        for q in log["quests"]:
            self.assertEqual((q["done"], q["current_chapter"], q["next"]), (0, 0, "0.0"))
            self.assertEqual(q["total"], sum(c["total"] for c in q["chapters"]))

    def test_done_marks_come_from_each_mode(self):
        store = active_store()
        progress = store.load()
        page = quests._workbook_pages("python")["printing"]
        # A workbook page counts only when EVERY exercise on it is solved.
        for ex in page["exercises"][:-1]:
            progress.mark_workbook("python", ex)
        store.save(progress)
        first = self._quest(quests.log(store.load()), "python")["chapters"][0]["objectives"][0]
        self.assertEqual((first["id"], first["done"]), ("printing", False))
        progress = store.load()
        progress.mark_workbook("python", page["exercises"][-1])
        progress.record_predict("js-typeof")
        store.save(progress)
        brain.record("eval", 30, 0, 10, language="python")
        data = weblab.load()
        data["solved"]["source-comment"] = "2026-12-06"
        weblab.save(data)

        log = quests.log(store.load())
        py = self._quest(log, "python")
        self.assertTrue(py["chapters"][0]["objectives"][0]["done"])
        self.assertEqual(py["next"], "0.1")
        def find(q, kind, oid, language=""):
            return next(o for c in q["chapters"] for o in c["objectives"]
                        if (o["kind"], o["id"], o["language"]) == (kind, oid, language))
        self.assertTrue(find(py, "brain", "eval", "python")["done"])
        js = self._quest(log, "javascript")
        self.assertFalse(find(js, "brain", "eval", "javascript")["done"])  # a Python round is not a JavaScript one
        self.assertTrue(find(js, "predict", "js-typeof")["done"])
        bb = self._quest(log, "bugbounty")
        self.assertTrue(find(bb, "weblab", "source-comment")["done"])
        self.assertEqual(bb["next"], "0.1")
        self.assertEqual(bb["done"], 2)  # the flag and the predict card

    def test_payload_says_where_to_go(self):
        o = quests.log(active_store().load())["quests"][0]["chapters"][0]["objectives"][0]
        for key in ("key", "kind", "kind_name", "id", "language", "language_name", "name", "mode", "done"):
            self.assertIn(key, o)
        self.assertEqual(o["mode"], MODES[o["kind"]])

    def test_the_route_adds_the_apps_language(self):
        from code_coach.api import server

        store = active_store()
        progress = store.load()
        progress.language = "javascript"
        store.save(progress)
        got = server.quest_log()
        self.assertEqual(got["language"], "javascript")
        self.assertEqual([q["id"] for q in got["quests"]], [q.id for q in quests.quests()])


if __name__ == "__main__":
    unittest.main()
