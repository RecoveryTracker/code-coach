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

    def test_one_page_number_is_that_page_alone(self):
        got = quests.wb("python", "2", "1")
        pages = quests._workbook_pages("python")
        self.assertEqual([pages[o.id]["number"] for o in got], [2, 1])
        self.assertEqual(got[1].id, "printing")  # page 1 of the Python book, by hand

    def test_a_page_range_skips_numbers_a_book_does_not_have(self):
        # The C book has no p.49-56, so p.81 is NOT the 81st page in its list (it once was read that way, and
        # "81-89" gave one page). By hand: the C book's p.81-89 are its nine heap and data-structure pages.
        got = [quests._workbook_pages("c")[o.id]["number"] for o in quests.wb("c", "81-89")]
        self.assertEqual(got, list(range(81, 90)))
        self.assertEqual(quests.wb("c", "81-81")[0].id, "c-malloc")

    def test_thresholds_are_thirds_rounded_up(self):
        # Worked out by hand: ceil(n/3), ceil(2n/3), n.
        for n, want in {20: (7, 14, 20), 10: (4, 7, 10), 6: (2, 4, 6), 3: (1, 2, 3), 2: (1, 2, 2), 1: (1, 1, 1),
                        0: ()}.items():
            self.assertEqual(quests.thresholds(n), want, n)
        self.assertEqual([quests.checks_for(d, 20) for d in (0, 6, 7, 13, 14, 19, 20)], [0, 0, 1, 1, 2, 2, 3])

    def test_the_bug_bounty_quest_starts_easy_and_keeps_the_web_lab_for_last(self):
        chapters = [[o.kind for o in c.objectives] for c in quests.quest("bugbounty").chapters]
        self.assertEqual(chapters[0][0], "workbook")
        self.assertFalse({"weblab", "styles", "drills"} & set(chapters[0]))
        for kinds in chapters:
            if "weblab" in kinds:  # once a chapter reaches the Web Lab, nothing easier comes after it
                self.assertEqual(set(kinds[kinds.index("weblab"):]), {"weblab"})
            others = [i for i, k in enumerate(kinds) if k not in ("workbook", "brain")]
            basics = [i for i, k in enumerate(kinds) if k in ("workbook", "brain")]
            if others and basics:
                self.assertLess(max(basics), min(others))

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

    def test_checks_come_from_each_mode(self):
        store = active_store()
        progress = store.load()
        page = quests._workbook_pages("python")["printing"]
        n = len(page["exercises"])
        # A page earns a check per third of its exercises; all but the last is short of the third check.
        for ex in page["exercises"][:-1]:
            progress.mark_workbook("python", ex)
        store.save(progress)
        first = self._quest(quests.log(store.load()), "python")["chapters"][0]["objectives"][0]
        self.assertEqual(first["id"], "printing")
        self.assertEqual((first["checks"], first["done"], first["solved"], first["of"]), (2, False, n - 1, n))
        progress = store.load()
        progress.mark_workbook("python", page["exercises"][-1])
        progress.record_predict("js-typeof")
        store.save(progress)
        brain.record("eval", 30, 0, 10, language="python")      # perfect: a check
        brain.record("eval", 30, 2, 10, language="python")      # two misses: no check
        data = weblab.load()
        data["solved"]["source-comment"] = "2026-12-06"
        weblab.save(data)

        log = quests.log(store.load())
        py = self._quest(log, "python")
        self.assertEqual((py["chapters"][0]["objectives"][0]["checks"], py["chapters"][0]["objectives"][0]["done"]),
                         (3, True))
        self.assertEqual(py["next"], "0.1")

        def find(q, kind, oid, language=""):
            return next(o for c in q["chapters"] for o in c["objectives"]
                        if (o["kind"], o["id"], o["language"]) == (kind, oid, language))
        self.assertEqual(find(py, "brain", "eval", "python")["checks"], 1)
        self.assertFalse(find(py, "brain", "eval", "python")["done"])
        js = self._quest(log, "javascript")
        self.assertEqual(find(js, "brain", "eval", "javascript")["checks"], 0)  # a Python round is not a JS one
        self.assertEqual(find(js, "predict", "js-typeof")["checks"], 1)
        bb = self._quest(log, "bugbounty")
        self.assertEqual(find(bb, "weblab", "source-comment")["checks"], 3)  # a flag is found once: all three
        self.assertEqual(bb["next"], "0.0")  # the flag is a later chapter: the first Workbook page is still next
        self.assertEqual(bb["done"], 1)  # the flag; the predict card has one check of three

        # Two more perfect rounds and two more passes fill the checks, and no more than three are ever given.
        for _ in range(3):
            brain.record("eval", 30, 0, 10, language="python")
        progress = store.load()
        for _ in range(4):
            progress.record_predict("js-typeof")
        store.save(progress)
        log = quests.log(store.load())
        self.assertEqual(find(self._quest(log, "python"), "brain", "eval", "python")["checks"], 3)
        self.assertEqual(find(self._quest(log, "javascript"), "predict", "js-typeof")["checks"], 3)

    def test_a_round_with_misses_counts_once_they_are_fixed_and_the_third_check_needs_a_perfect_round(self):
        """The user's rule (2026-12-17): misses are allowed if you go back and fix them; the third check needs a
        round with no misses on the first try."""
        from fastapi import HTTPException

        from code_coach.api import server
        from code_coach.api.schemas import BrainClearedRequest, BrainResultRequest

        def clear(r):
            return server.brain_cleared(BrainClearedRequest(round=r))

        def checks():
            q = self._quest(quests.log(active_store().load()), "python")
            return next(o for c in q["chapters"] for o in c["objectives"]
                        if (o["kind"], o["id"], o["language"]) == ("brain", "eval", "python"))["checks"]

        rounds = []
        for _ in range(4):
            got = server.brain_result(BrainResultRequest(activity="eval", seconds=30, errors=2, total=10,
                                                         language="python"))
            self.assertTrue(got["round"])
            rounds.append(got["round"])
        self.assertEqual(len(set(rounds)), 4)
        self.assertEqual(checks(), 0)  # misses not fixed yet
        self.assertEqual(clear(rounds[0]), {"ok": True})
        self.assertEqual(checks(), 1)
        clear(rounds[0])  # twice is still one round
        self.assertEqual(checks(), 1)
        for r in rounds[1:]:
            clear(r)
        self.assertEqual(checks(), 2)  # four fixed rounds, but none perfect: the third check waits
        brain.record("eval", 30, 0, 10, language="python")
        self.assertEqual(checks(), 3)
        with self.assertRaises(HTTPException) as no:
            clear("nope")
        self.assertEqual(no.exception.status_code, 404)

    def test_brain_checks_rule(self):
        self.assertEqual([quests.brain_checks(p, f) for p, f in ((0, 0), (0, 1), (0, 9), (1, 0), (1, 1), (1, 9), (3, 0))],
                         [0, 1, 2, 1, 2, 3, 3])

    def test_next_moves_on_at_the_first_check(self):
        progress = active_store().load()
        progress.record_predict("js-typeof")
        active_store().save(progress)
        js = self._quest(quests.log(active_store().load()), "javascript")
        key = next(o["key"] for c in js["chapters"] for o in c["objectives"] if o["id"] == "js-typeof")
        self.assertNotEqual(js["next"], key)
        self.assertEqual(js["next"], "0.0")

    def test_history_lists_only_what_was_played(self):
        self.assertEqual(quests.history(active_store().load())["groups"], [])
        progress = active_store().load()
        progress.mark_workbook("python", quests._workbook_pages("python")["printing"]["exercises"][0])
        progress.record_regex("rx-backreference")  # in no quest: it goes under Elsewhere
        active_store().save(progress)
        brain.record("eval", 30, 3, 10, language="python")  # a round with misses still counts as played
        hist = quests.history(active_store().load())
        py = next(g for g in hist["groups"] if g["id"] == "python")
        got = {(o["kind"], o["id"]) for c in py["chapters"] for o in c["objectives"]}
        self.assertEqual(got, {("workbook", "printing"), ("brain", "eval")})
        played = [o for c in py["chapters"] for o in c["objectives"]]
        self.assertEqual({o["checks"] for o in played}, {0})
        brain_item = next(o for o in played if o["kind"] == "brain")
        self.assertEqual(brain_item["last"], brain._load()["results"][-1]["day"])
        for g in hist["groups"]:
            for c in g["chapters"]:
                for o in c["objectives"]:
                    self.assertIn(o["mode"], MODES.values())

    def test_history_puts_what_no_quest_names_under_elsewhere(self):
        # Quests grow until every page is in one, so the test takes a page out of them itself rather than hoping
        # one is left over.
        import dataclasses
        from unittest import mock

        loose = next(iter(quests._workbook_pages("python")))
        gone = Objective("workbook", loose, "python")
        without = tuple(
            dataclasses.replace(q, chapters=tuple(
                dataclasses.replace(c, objectives=tuple(o for o in c.objectives if o != gone)) for c in q.chapters))
            for q in quests.quests())
        progress = active_store().load()
        progress.mark_workbook("python", quests._workbook_pages("python")[loose]["exercises"][0])
        active_store().save(progress)
        with mock.patch.object(quests, "quests", lambda: without):
            hist = quests.history(active_store().load())
        self.assertEqual(hist["groups"][-1]["title"], "Elsewhere")
        items = [o for c in hist["groups"][-1]["chapters"] for o in c["objectives"]]
        self.assertEqual([(o["kind"], o["id"], o["language"]) for o in items], [("workbook", loose, "python")])

    def test_a_shared_topic_a_quest_names_is_not_also_elsewhere(self):
        from code_coach import concepts as c
        from code_coach.concepts import store as concept_store

        t = c.topic("json-data-formats")  # shown in every language; Interview ready names it (in Python)
        data = concept_store.load()
        data["seen"][c.question_key(t.id, t.questions[0].ask)] = "2026-12-14"
        concept_store._save(data)
        titles = [g["title"] for g in quests.history(active_store().load())["groups"]]
        self.assertIn("Interview ready", titles)
        self.assertNotIn("Elsewhere", titles)

    def test_the_history_route(self):
        from code_coach.api import server

        got = server.quest_history()
        self.assertEqual((got["groups"], got["max_checks"]), ([], 3))
        self.assertIn("language", got)

    def test_payload_says_where_to_go(self):
        o = quests.log(active_store().load())["quests"][0]["chapters"][0]["objectives"][0]
        for key in ("key", "kind", "kind_name", "id", "language", "language_name", "name", "mode", "checks", "done"):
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
