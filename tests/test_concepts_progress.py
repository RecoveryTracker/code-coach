"""Concepts: the found-by-name banks, the headings, the saved marks (concepts.json) and how quests read them."""

from __future__ import annotations

import unittest

from fastapi import HTTPException

from code_coach import concepts, quests
from code_coach.concepts import store
from code_coach.progress.store import active_store


def _clear() -> None:
    p = store._path()
    if p.exists():
        p.unlink()


class BankTests(unittest.TestCase):
    def test_every_bank_file_loads(self):
        concepts.topics()
        self.assertEqual(concepts.LOAD_ERRORS, {})

    def test_the_new_banks_are_found_by_name(self):
        ids = {t.id for t in concepts.topics()}
        for wanted in ("json-data-formats", "data-types", "c-memory-basics", "latest-versions", "history-python",
                       "history-c", "cs-pioneers", "famous-bugs"):
            self.assertIn(wanted, ids)

    def test_json_is_explained(self):
        t = concepts.topic("json-data-formats")
        self.assertEqual(t.questions[0].ask, "What is a JSON file?")

    def test_every_topic_sits_under_a_known_heading(self):
        for t in concepts.topics():
            with self.subTest(t.id):
                self.assertIn(concepts.group_of(t), concepts.GROUPS)
        self.assertEqual(concepts.group_of(concepts.topic("python-semantics")), "Your language")
        self.assertEqual(concepts.group_of(concepts.topic("web-http-fetch-caching")), "Web")
        self.assertEqual(concepts.group_of(concepts.topic("os-internals")), "Systems")

    def test_the_screen_orders_the_same_headings_as_the_server(self):
        # An unknown heading silently sorts last on the screen, so nothing else notices a missed edit.
        import re
        from pathlib import Path
        ts = (Path(__file__).resolve().parents[1] / "web/src/lib/concepts.ts").read_text(encoding="utf-8")
        block = re.search(r"GROUP_ORDER = \[(.*?)\]", ts, re.S).group(1)
        self.assertEqual(tuple(re.findall(r'"([^"]+)"', block)), concepts.GROUPS)

    def test_the_foundations_topics_are_found(self):
        ids = {t.id for t in concepts.topics()}
        for wanted in ("git-practice", "github-collab", "bash-shell", "linux-basics", "dns", "apis-rest",
                       "rpc-graphql"):
            self.assertIn(wanted, ids)

    def test_the_latest_versions_say_when_they_were_true(self):
        t = concepts.topic("latest-versions")
        self.assertIn("December 2026", t.name)
        dated = [q for q in t.questions if "As of December 2026" in q.answer or "as of December 2026" in q.answer]
        self.assertGreaterEqual(len(dated), 8)

    def test_keys_are_unique_and_follow_the_words_not_the_position(self):
        keys = [concepts.question_key(t.id, q.ask) for t in concepts.topics() for q in t.questions]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(concepts.question_key("x", "What?"), concepts.question_key("x", " What? "))
        self.assertNotEqual(concepts.question_key("x", "What?"), concepts.question_key("y", "What?"))

    def test_the_payload_carries_keys_and_headings(self):
        data = concepts.payload("python")
        self.assertTrue(all(t["group"] for t in data))
        self.assertTrue(all(q["key"].startswith(t["id"] + ":") for t in data for q in t["questions"]))


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.assertNotIn(".code_coach", str(active_store().path))  # never the real progress
        _clear()
        self.addCleanup(_clear)
        self.key = concepts.question_key("data-types", concepts.topic("data-types").questions[0].ask)

    def test_nothing_saved_reads_as_empty(self):
        self.assertEqual(store.summary(), {"seen": [], "had": [], "again": []})

    def test_had_and_again_are_the_latest_verdict_and_both_count_as_seen(self):
        store.mark(self.key, "again")
        self.assertEqual(store.summary(), {"seen": [self.key], "had": [], "again": [self.key]})
        store.mark(self.key, "had")
        self.assertEqual(store.summary(), {"seen": [self.key], "had": [self.key], "again": []})
        store.mark(self.key, "seen")
        self.assertEqual(store.summary()["had"], [self.key])

    def test_unknown_key_or_verdict_is_refused(self):
        with self.assertRaises(KeyError):
            store.mark("nope:12345678", "seen")
        with self.assertRaises(ValueError):
            store.mark(self.key, "maybe")

    def test_a_broken_file_reads_as_empty(self):
        store._path().write_text("[not json", encoding="utf-8")
        self.assertEqual(store.summary(), {"seen": [], "had": [], "again": []})

    def test_routes(self):
        from code_coach.api import server

        got = server.concepts_mark(server.ConceptMarkRequest(key=self.key, verdict="had"))
        self.assertEqual(got["had"], [self.key])
        self.assertEqual(server.concepts_progress()["seen"], [self.key])
        for bad in (server.ConceptMarkRequest(key="nope", verdict="seen"),
                    server.ConceptMarkRequest(key=self.key, verdict="x")):
            with self.assertRaises(HTTPException) as ctx:
                server.concepts_mark(bad)
            self.assertEqual(ctx.exception.status_code, 400)


class QuestTests(unittest.TestCase):
    def setUp(self):
        _clear()
        self.addCleanup(_clear)

    def _objective(self, quest_id: str, topic_id: str) -> dict:
        log = quests.log(active_store().load())
        q = next(q for q in log["quests"] if q["id"] == quest_id)
        return next(o for ch in q["chapters"] for o in ch["objectives"]
                    if o["kind"] == "concepts" and o["id"] == topic_id)

    def test_a_topic_ticks_only_when_every_question_was_revealed(self):
        t = concepts.topic("json-data-formats")
        keys = [concepts.question_key(t.id, q.ask) for q in t.questions]
        for k in keys[:-1]:
            store.mark(k, "seen")
        self.assertFalse(self._objective("interview", "json-data-formats")["done"])
        store.mark(keys[-1], "again")  # a "not yet" was still seen
        self.assertTrue(self._objective("interview", "json-data-formats")["done"])

    def test_shared_topics_do_not_switch_the_language_but_a_language_topic_does(self):
        self.assertEqual(self._objective("interview", "json-data-formats")["language"], "")
        self.assertEqual(self._objective("c-memory", "c-semantics")["language"], "c")

    def test_the_new_quests_are_there(self):
        ids = {q.id for q in quests.quests()}
        for wanted in ("interview", "data-types", "sql", "c-memory", "cpp"):
            self.assertIn(wanted, ids)


if __name__ == "__main__":
    unittest.main()
