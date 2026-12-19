"""The quiz picking up where you left it: web/src/lib/gotchaResume.ts, bundled with esbuild and run in node.

The rules, written out by hand here: a snapshot keeps the card, your answer and its reveal only when the reveal came
back, the reasoning cut to 300 characters, the last 10 cards shown; it reads back only when it is the right version
and shape; it is used only for its own language and for 12 hours; the in-page copy wins over storage; a stale or
corrupt one is removed; a refused store never throws.
"""

from __future__ import annotations

import atexit
import functools
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from tests.esbuild_cmd import esbuild_argv

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / "esbuild" / "bin" / "esbuild"
NODE = shutil.which("node")

HOUR = 60 * 60 * 1000

# A script per test: `m` is the module, `store()` a fresh Map-backed store, `refusing` one that throws on everything.
HARNESS = """
import * as m from "./resume.mjs";
import { readFileSync } from "node:fs";
const store = () => { const d = new Map(); return { d, getItem: (k) => d.has(k) ? d.get(k) : null,
  setItem: (k, v) => { d.set(k, String(v)); }, removeItem: (k) => { d.delete(k); } }; };
const refusing = { getItem() { throw new Error("no"); }, setItem() { throw new Error("no"); },
  removeItem() { throw new Error("no"); } };
const card = (id = "py-score-90", language = "python") => ({ id, language, code: "print(1)", options: ["1", "2", "3", "4"],
  summary: { language, total: 10, seen: 1 }, why_picked: "new" });
const answer = (correct = false) => ({ correct, answer: "1", answer_index: 0, summary: { language: "python", total: 10, seen: 2 } });
const snap = (o = {}) => m.makeSnapshot({ card: card(), chosen: null, result: null, note: "", noteOpen: false,
  daily: false, recent: [], now: 1000, ...o });
const out = await (async () => { %s })();
process.stdout.write(JSON.stringify(out ?? null));
"""


@functools.cache
def _bundle_dir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="gotcha_resume_test_"))
    atexit.register(shutil.rmtree, tmp, True)
    built = subprocess.run(
        [*esbuild_argv(NODE, ESBUILD), str(WEB / "src" / "lib" / "gotchaResume.ts"), "--bundle", "--format=esm",
         "--platform=node", f"--outfile={tmp / 'resume.mjs'}", "--log-level=error"],
        capture_output=True, text=True, timeout=120,
    )
    assert built.returncode == 0, built.stderr
    return tmp


def run(body: str):
    tmp = _bundle_dir()
    script = tmp / f"t{abs(hash(body))}.mjs"
    script.write_text(HARNESS % body, encoding="utf-8")
    ran = subprocess.run([NODE, str(script)], capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=tmp)
    assert ran.returncode == 0, ran.stderr[-2000:]
    return json.loads(ran.stdout)


@unittest.skipUnless(NODE and ESBUILD.exists(), "needs node and web/node_modules/esbuild")
class SnapshotTests(unittest.TestCase):
    def test_an_answer_counts_only_once_its_reveal_is_back(self):
        got = run("""return [
          [snap({ chosen: 2, result: null }).chosen, snap({ chosen: 2, result: null }).result],
          [snap({ chosen: 2, result: answer(true) }).chosen, snap({ chosen: 2, result: answer(true) }).result.correct],
          [snap({ chosen: null, result: answer() }).chosen, snap({ chosen: null, result: answer() }).result]];""")
        self.assertEqual(got, [[None, None], [2, True], [None, None]])

    def test_the_note_is_cut_and_only_the_last_ten_cards_are_kept(self):
        got = run("""const s = snap({ note: "x".repeat(350), recent: Array.from({ length: 13 }, (_, i) => "c" + i) });
          return [s.note.length, s.recent, s.language, s.v];""")
        self.assertEqual(got, [300, [f"c{i}" for i in range(3, 13)], "python", 1])

    def test_a_snapshot_is_a_copy_not_the_live_objects(self):
        got = run("""const c = card(); const s = m.makeSnapshot({ card: c, chosen: null, result: null, note: "",
            noteOpen: false, daily: true, recent: [], now: 1 }); c.code = "changed"; return [s.card.code, s.daily];""")
        self.assertEqual(got, ["print(1)", True])

    def test_it_reads_back_only_when_whole_and_the_right_version(self):
        got = run("""const good = m.serialize(snap({ chosen: 1, result: answer() }));
          const tweak = (f) => { const o = JSON.parse(good); f(o); return JSON.stringify(o); };
          return [
            m.parseSnapshot(good) !== null,
            m.parseSnapshot(null), m.parseSnapshot(""), m.parseSnapshot("{not json"), m.parseSnapshot("[]"),
            m.parseSnapshot(tweak((o) => { o.v = 2; })),
            m.parseSnapshot(tweak((o) => { o.card.options = []; })),
            m.parseSnapshot(tweak((o) => { o.language = "c"; })),
            m.parseSnapshot(tweak((o) => { o.chosen = 4; })),
            m.parseSnapshot(tweak((o) => { o.chosen = 1.5; })),
            m.parseSnapshot(tweak((o) => { o.result = null; })),
            m.parseSnapshot(tweak((o) => { o.recent = [1]; })),
            m.parseSnapshot(tweak((o) => { delete o.savedAt; })),
            m.parseSnapshot(m.serialize(snap())) !== null];""")
        self.assertEqual(got, [True] + [None] * 12 + [True])

    def test_stale_for_another_language_after_twelve_hours_or_from_the_future(self):
        got = run(f"""const s = snap({{ now: 0 }}); return [
          m.staleReason(s, "python", 12 * {HOUR}), m.staleReason(s, "python", 12 * {HOUR} + 1),
          m.staleReason(s, "javascript", 5), m.staleReason(snap({{ now: 120000 }}), "python", 0)];""")
        self.assertEqual(got, ["", "too old", "another language", "saved in the future"])

    def test_storage_round_trip_and_the_in_page_copy(self):
        got = run(f"""const st = store(); m.forgetMemory();
          m.saveSnapshot(snap({{ chosen: 3, result: answer(true), now: 0 }}), st);
          const kept = [...st.d.keys()];
          m.forgetMemory();                                  // a reload: only storage is left
          const back = m.loadResumable("python", {HOUR}, st);
          const other = m.loadResumable("javascript", {HOUR}, st);
          m.forgetMemory();
          const old = m.loadResumable("python", 13 * {HOUR}, st); // stale: removed
          return [kept, back.chosen, back.result.correct, other, old, [...st.d.keys()]];""")
        self.assertEqual(got, [["code-coach:gotchas-place:python"], 3, True, None, None, []])

    def test_a_corrupt_saved_place_is_removed_and_a_refusing_store_never_throws(self):
        got = run("""const st = store(); m.forgetMemory(); st.setItem(m.resumeKey("python"), "{junk");
          const a = m.loadResumable("python", 1000, st);
          m.saveSnapshot(snap(), refusing);                    // the in-page copy still holds it
          const b = m.loadResumable("python", 1000, refusing);
          m.clearSnapshot("python", refusing);
          const c = m.loadResumable("python", 1000, refusing);
          return [a, [...st.d.keys()], b && b.card.id, c];""")
        self.assertEqual(got, [None, [], "py-score-90", None])


if __name__ == "__main__":
    unittest.main()
