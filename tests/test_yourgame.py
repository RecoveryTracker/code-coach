"""Your game: every starter runs, and every mod's check tells a game without the mod from one with it.

Mods are taken in any order, so each round here shuffles a starter's cards and adds them one at a time to the same
program: just before a card its check must fail, just after it must pass, and at the end every check must still pass.
"""

from __future__ import annotations

import random
import shutil
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from code_coach import yourgame as yg
from code_coach.yourgame import store

#: How many shuffled orders to play, besides the written one and its reverse.
SHUFFLES = 2


def orders(s: yg.Starter):
    """The cards as written, backwards, and shuffled, each moved later only when it needs another first."""
    rng = random.Random(20261223)
    lists = [list(s.mods), list(reversed(s.mods))] + [rng.sample(s.mods, len(s.mods)) for _ in range(SHUFFLES)]
    for left in lists:
        done: list[yg.Mod] = []
        while left:
            m = next(m for m in left if set(m.needs) <= {d.id for d in done})
            left.remove(m)
            done.append(m)
        yield done


@unittest.skipUnless(shutil.which("node"), "needs node")
class ModTests(unittest.TestCase):
    def all_true(self, jobs):
        """jobs: (words, starter, code, check or None for health, should it pass)."""
        def run(job):
            words, s, code, m, want = job
            got = yg.play(s, code, m.check if m else s.health)
            return None if got.passed == want else f"{words}: passed={got.passed} {got.message}"
        with ThreadPoolExecutor(3) as pool:
            wrong = [w for w in pool.map(run, jobs) if w]
        self.assertEqual(wrong, [])

    def test_every_starter_runs(self):
        self.assertEqual((len(yg.starters()) >= 3, yg.LOAD_ERRORS), (True, {}))
        self.all_true([(s.id, s, s.code, None, True) for s in yg.starters()])

    def test_dodge_cards_work_in_any_order(self):
        self.any_order("dodge")

    def test_drift_cards_work_in_any_order(self):
        self.any_order("drift")

    def test_leap_cards_work_in_any_order(self):
        self.any_order("leap")

    def test_every_starter_has_an_any_order_test(self):
        for s in yg.starters():
            self.assertTrue(hasattr(self, f"test_{s.id}_cards_work_in_any_order"), s.id)

    def any_order(self, starter_id):
        jobs = {}
        for s in [yg.starter(starter_id)]:
            for order in orders(s):
                code, names = s.code, []
                for m in order:
                    jobs[(s.id, code, m.id)] = (f"{s.id}: {m.id} before it, on {names}", s, code, m, False)
                    code = yg.apply(code, m.edits)
                    names.append(m.id)
                    jobs[(s.id, code, m.id)] = (f"{s.id}: {names}", s, code, m, True)
                    jobs[(s.id, code, "")] = (f"{s.id} runs with {names}", s, code, None, True)
                for m in order:
                    jobs[(s.id, code, m.id)] = (f"{s.id}: {m.id} at the end of {names}", s, code, m, True)
        self.all_true(jobs.values())

    def with_card(self, starter_id, mod_id, *swaps):
        """The program with a card's own edits, then some of its text swapped for something else."""
        s = yg.starter(starter_id)
        wanted = [yg.mod(s, mod_id)]
        while wanted[0].needs:
            wanted.insert(0, yg.mod(s, wanted[0].needs[0]))
        code = s.code
        for m in wanted:
            code = yg.apply(code, m.edits)
        for old, new in swaps:
            self.assertIn(old, code)
            code = code.replace(old, new)
        return s, code, yg.mod(s, mod_id)

    def test_other_ways_to_do_it_pass(self):
        ways = [
            ("dodge", "slowmo", ("dt / 2", "dt / 3")),
            ("dodge", "lives", ("enemies = enemies.filter((e) => e !== hit);", "enemies.splice(enemies.indexOf(hit), 1);")),
            ("dodge", "coins", ("ctx.fillRect(c.x, c.y, c.size, c.size)",
                                "{ ctx.beginPath(); ctx.arc(c.x + 8, c.y + 8, 8, 0, 7); ctx.fill(); }")),
            ("dodge", "zigzag", ("e.x += Math.sin(e.y / 25) * 90 * dt;", "e.vx ??= 60; e.x += e.vx * dt;")),
            ("drift", "smash", ("rocks = rocks.filter((r) => r !== rock);", "rocks.splice(rocks.indexOf(rock), 1);")),
            ("drift", "blaster", ("e.key === ' ' && !e.repeat", "e.key === ' '")),
            ("drift", "brakes", ("0.96", "0.9")),
            ("leap", "hop", ("player.vy = -200", "player.vy = 0")),
            ("leap", "spikes", ("x: 250", "x: 200")),
        ]
        jobs = []
        for starter_id, mod_id, swap in ways:
            s, code, m = self.with_card(starter_id, mod_id, swap)
            jobs.append((f"{starter_id}/{mod_id} {swap[1]}", s, code, m, True))
        self.all_true(jobs)

    def test_mistakes_get_the_right_words(self):
        half = "rocks.push(makeRock(rock.x, rock.y, rock.r / 2));"
        mistakes = [
            ("dodge", "lives", "more than one life", [("enemies = enemies.filter((e) => e !== hit);", "")]),
            ("dodge", "lives", "3 lives back", [("  lives = 3;\n", "")]),
            ("dodge", "best", "worse second game", [("Math.max(best, score)", "score")]),
            ("dodge", "slowmo", "player got slower", [("const dt = Math.min(", "const dt = (keys.has(' ') ? 0.5 : 1) * Math.min(")]),
            ("dodge", "updown", "off the top", [("player.y = Math.max(0, Math.min(canvas.height - player.size, player.y));", "")]),
            ("dodge", "pause", "stayed paused", [("paused = !paused", "paused = true")]),
            ("dodge", "coins", "still there", [("!c.caught && ", "")]),
            ("drift", "split", "same rock", [(f"{half}\n      {half}",
                                             "const h = makeRock(rock.x, rock.y, rock.r / 2); rocks.push(h, h);")]),
            ("drift", "blaster", "never go away", [("b.life -= dt;", "")]),
            ("drift", "lives", "right after coming back", [("safe = 2;", "")]),
            ("drift", "waves", "had 4 rocks and the next had 4", [("wave += 1;", "")]),
            ("leap", "double", "third jump", [("airJump = false;", "")]),
            ("leap", "mover", "slid away", [("if (riding) player.x += p.vx * dt;", "")]),
            ("leap", "clock", "after you win", [("  seconds += dt;\n", ""), ("  update(dt);", "  seconds += dt;\n  update(dt);")]),
            ("leap", "coins", "counted twice", [("coins = coins.filter((c) => !touching(player, c));", "")]),
            ("leap", "level2", "back to level one", [("  platforms = levelOne.platforms;\n", "")]),
        ]
        for starter_id, mod_id, words, swaps in mistakes:
            with self.subTest(mod=mod_id, words=words):
                s, code, m = self.with_card(starter_id, mod_id, *swaps)
                got = yg.play(s, code, m.check)
                self.assertFalse(got.passed)
                self.assertIn(words, got.message)

    def test_a_program_that_breaks_never_passes_a_card(self):
        s = yg.starter("dodge")
        m = yg.mod(s, "sizes")
        good = yg.apply(s.code, m.edits)
        self.assertTrue(yg.check_mod(s, m, good).passed)
        self.assertIn("line", yg.check_mod(s, m, good + "\nif (").message)
        self.assertIn("never ends", yg.check_mod(s, m, good.replace("score += dt;", "while (true) {}")).message)
        # The card's goal is met, but the game crashes when you touch another key.
        self.assertFalse(yg.check_mod(s, m, good.replace(
            "keys.add(e.key);", "keys.add(e.key); if (e.key === 'ArrowDown') oops();")).passed)

    def test_leap_can_be_won_on_both_levels(self):
        s = yg.starter("leap")
        bot = """
cc.press('ArrowRight');
for (let i = 0; i < 1200 && state !== 'won'; i++) {
  const p = platforms.find((q) => player.onGround && player.x < q.x + q.w && player.x + player.w > q.x &&
                                  Math.abs(player.y + player.h - q.y) < 1);
  if (p && player.x + player.w > p.x + p.w - 6) { cc.press('ArrowUp'); cc.release('ArrowUp'); }
  cc.frames(1);
}
expect(state === 'won', 'stuck');
"""
        for code in (s.code, yg.apply(s.code, yg.mod(s, "level2").edits)):
            self.assertTrue(yg.play(s, code, bot).passed)


class CardTests(unittest.TestCase):
    def test_cards_are_complete(self):
        for s in yg.starters():
            ids = [m.id for m in s.mods]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertGreaterEqual(len(ids), yg.STAGES[-1][0])
            self.assertLessEqual(max(map(len, s.code.splitlines())), 100)
            for m in s.mods:
                self.assertIn(m.level, (1, 2, 3))
                self.assertTrue(set(m.needs) <= set(ids))
                self.assertTrue(20 <= len(m.goal) <= 130 and 20 <= len(m.hint) <= 140, (s.id, m.id))

    def test_an_edit_needs_exactly_one_line(self):
        self.assertEqual(yg.apply("a\n  b\nc", (yg.after("b", "x"), yg.before("b", "y"), yg.instead("c", "z"))),
                         "a\ny\n  b\nx\nz")
        for code in ("a", "b\nb"):
            with self.assertRaises(ValueError):
                yg.apply(code, (yg.after("b", "x"),))

    def test_stages(self):
        self.assertEqual([yg.stage(n) for n in (0, 1, 2, 9, 10, 25)],
                         [("Prototype", 2), ("Prototype", 1), ("Playable", 3), ("Polished", 1),
                          ("Masterpiece", 0), ("Masterpiece", 0)])


class StoreTests(unittest.TestCase):
    """The checks themselves are played above, so here a check's answer is made up."""

    def setUp(self):
        store._path().unlink(missing_ok=True)
        self.addCleanup(store._path().unlink, missing_ok=True)

    def answers(self, passed):
        for name in ("check_mod", "healthy"):
            p = mock.patch.object(yg, name, return_value=yg.CheckResult(passed, "" if passed else "no"))
            p.start()
            self.addCleanup(p.stop)

    def hand(self):
        return [c["id"] for c in store.overview()["game"]["hand"]]

    def test_pick_a_starter_and_come_back_to_it(self):
        self.assertIsNone(store.overview()["game"])
        got = store.pick("dodge", "  Gold rush ")
        self.assertEqual((got["current"], got["game"]["name"], got["game"]["stage"]), ("dodge", "Gold rush", "Prototype"))
        self.assertEqual(len(got["game"]["hand"]), 3)
        store.save("dodge", "// mine")
        self.assertEqual(store.pick("leap")["game"]["name"], "Leap")
        self.assertEqual(store.pick("dodge")["game"]["code"], "// mine")
        with self.assertRaises(store.Refused):
            store.pick("nope")

    def test_a_late_save_lands_in_its_own_game(self):
        store.pick("dodge")
        store.pick("leap")
        store.save("dodge", "// late")
        self.assertNotEqual(store.overview()["game"]["code"], "// late")
        self.assertEqual(store.load()["games"]["dodge"]["code"], "// late")

    def test_a_finished_card_counts_once_and_is_replaced(self):
        self.answers(True)
        store.pick("dodge")
        first, *rest = self.hand()
        got = store.finish("dodge", first, "// one")
        self.assertEqual((got["passed"], got["new"], got["pays"]), (True, True, True))
        self.assertEqual(self.hand()[:2], rest)
        self.assertEqual(len(self.hand()), 3)
        again = store.finish("dodge", first, "// two")
        self.assertEqual((again["passed"], again["new"], again["pays"]), (True, False, False))
        self.assertEqual(len(store.overview()["game"]["mods"]), 1)

    def test_a_failed_check_keeps_the_code_and_nothing_else(self):
        self.answers(False)
        store.pick("dodge")
        got = store.finish("dodge", self.hand()[0], "// try")
        self.assertEqual((got["passed"], got["new"], got["message"]), (False, False, "no"))
        self.assertEqual((got["state"]["game"]["code"], got["state"]["game"]["mods"]), ("// try", []))

    def test_a_card_waits_for_the_one_it_needs(self):
        self.answers(True)
        store.pick("drift")
        seen = set()
        for _ in range(8):
            seen |= set(self.hand())
            store.deal()
        self.assertIn("blaster", seen)
        self.assertNotIn("smash", seen)
        store.finish("drift", "blaster", "// b")
        for _ in range(8):
            seen |= set(self.hand())
            store.deal()
        self.assertIn("smash", seen)
        self.assertNotIn("split", seen)

    def test_dealing_shows_every_card_in_the_end(self):
        store.pick("leap")
        seen = set(self.hand())
        for _ in range(4):
            before = self.hand()
            store.deal()
            self.assertNotEqual(self.hand(), before)
            seen |= set(self.hand())
        self.assertEqual(seen, {m.id for m in yg.starter("leap").mods})

    def test_a_hint_then_one_way_and_a_shown_card_does_not_pay(self):
        self.answers(True)
        store.pick("dodge")
        card = self.hand()[0]
        shown = lambda: next(c for c in store.overview()["game"]["hand"] if c["id"] == card)
        self.assertEqual((shown()["hint"], shown()["edits"]), ("", []))
        store.ask(card)
        self.assertTrue(shown()["hint"])
        self.assertEqual(shown()["edits"], [])
        store.ask(card)
        self.assertTrue(shown()["edits"])
        got = store.finish("dodge", card, "// x")
        self.assertEqual((got["new"], got["pays"]), (True, False))

    def test_your_own_idea(self):
        self.answers(True)
        store.pick("dodge")
        with self.assertRaises(store.Refused):
            store.own_idea("dodge", "Nothing", yg.starter("dodge").code + "\n\n")
        with self.assertRaises(store.Refused):
            store.own_idea("dodge", "  ", "// new")
        got = store.own_idea("dodge", "Rainbow trail", "// new")
        self.assertEqual((got["new"], got["state"]["game"]["mods"][0]["title"]), (True, "Rainbow trail"))

    def test_going_back_loses_nothing(self):
        self.answers(True)
        store.pick("dodge")
        store.finish("dodge", self.hand()[0], "// good")
        store.save("dodge", "// broken")
        got = store.restore(0)["game"]
        self.assertEqual(got["code"], yg.starter("dodge").code)
        self.assertEqual(len(got["mods"]), 1)
        self.assertEqual(got["versions"][0]["title"], "Before going back")
        self.assertEqual(store.restore(got["versions"][0]["n"])["game"]["code"], "// broken")

    def test_routes(self):
        from code_coach.api import server
        from code_coach.api.schemas import YourGameRequest as Ask

        self.assertIsNone(server.yourgame_state()["game"])
        self.assertIn("__cc", server.yourgame_state()["harness"])
        with self.assertRaises(server.HTTPException) as e:
            server.yourgame_do("deal", Ask())
        self.assertEqual((e.exception.status_code, e.exception.detail), (400, "Pick a starter first."))
        with self.assertRaises(server.HTTPException) as e:
            server.yourgame_do("nope", Ask())
        self.assertEqual(e.exception.status_code, 404)
        server.yourgame_do("pick", Ask(starter="dodge"))
        self.assertEqual(server.yourgame_do("name", Ask(title="Rain"))["game"]["name"], "Rain")
        self.answers(True)
        card = self.hand()[0]
        self.assertTrue(server.yourgame_do("ask", Ask(mod=card))["game"]["hand"][0]["hint"])
        self.assertTrue(server.yourgame_do("check", Ask(starter="dodge", mod=card, code="// a"))["new"])
        self.assertTrue(server.yourgame_do("idea", Ask(starter="dodge", title="Sky", code="// b"))["new"])
        self.assertEqual(server.yourgame_do("restore", Ask(version=1))["game"]["code"], "// a")

    def test_a_damaged_file_is_survived(self):
        store._path().parent.mkdir(parents=True, exist_ok=True)
        for text in ('{"current": "nope", "games": {"dodge": {"code": "// x", "mods": 3, "hand": [1], "help": []}, "zzz": {}}}',
                     '{"games": []}', "[1]", "{"):
            store._path().write_text(text)
            store.overview()
        store._path().write_text('{"current": "nope", "games": {"dodge": {"code": "// x", "versions": [{"n": "a"}]}}}')
        self.assertEqual(store.overview()["game"]["versions"][0]["title"], "The starter")


if __name__ == "__main__":
    unittest.main()
