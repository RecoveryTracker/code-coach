"""Bash: the wall every script runs behind, the Workbook's Bash book, and the lines there are to type.

The Gotchas deck is held by `tests/test_gotchas_langs.py -k bash-deck`, like every other language's.
Nothing here ever runs a script that would do harm if the wall failed: it is probed with reads and with `touch`.
"""

from __future__ import annotations

import subprocess
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

from code_coach import bashbox, engine
from code_coach.engine import run_code
from code_coach.workbook import matches, pages

NEEDS_BOX = unittest.skipIf(bashbox.missing(), bashbox.missing() or "bubblewrap is here")


def run(code: str, timeout: float = 10) -> tuple[str, str, int]:
    return run_code(code, language="bash", timeout=timeout)


class NoBoxTests(unittest.TestCase):
    """Without the wall there is no Bash: this must hold on every machine."""

    def test_without_bubblewrap_nothing_runs(self) -> None:
        with mock.patch.object(bashbox, "find", return_value=None), \
                mock.patch.object(engine.subprocess, "Popen", side_effect=AssertionError("it ran something")):
            out, err, status = run("echo hi")
        self.assertEqual((out, status), ("", 127))
        self.assertRegex(err, "bubblewrap")

    def test_the_command_is_always_bubblewrap(self) -> None:
        with mock.patch.object(bashbox, "find", return_value="/usr/bin/bwrap"):
            argv = engine._interpreter_for(Path("/tmp/x.sh"))
        self.assertEqual(argv[0], "/usr/bin/bwrap")
        self.assertIn("--unshare-all", argv)
        self.assertNotIn("--share-net", argv)
        # Everything of this computer that a script can see, and all of it read-only.
        self.assertNotIn("--bind", argv)
        shown = {argv[i + 1] for i, a in enumerate(argv) if a.startswith("--ro-bind")}
        self.assertEqual(shown, {"/usr", "/etc/alternatives", str(bashbox.PRACTICE), "/tmp/x.sh"})


@NEEDS_BOX
class WallTests(unittest.TestCase):
    def test_a_script_cannot_see_this_computers_files(self) -> None:
        out, _, _ = run(f'for d in "{Path.home()}" "{bashbox.PRACTICE}" /etc/passwd /root /var; do\n'
                        '  [[ -e "$d" ]] && echo "sees $d"\ndone\nls -A /home')
        self.assertEqual(out, "learner\n")

    def test_the_system_is_read_only(self) -> None:
        out, err, _ = run("touch /usr/code-coach-probe || echo refused")
        self.assertEqual(out, "refused\n")
        self.assertIn("Read-only", err)

    def test_there_is_no_network(self) -> None:
        out, _, _ = run("tail -n +3 /proc/net/dev | cut -d : -f 1 | tr -d ' '")
        self.assertEqual(out, "lo\n")

    def test_the_servers_environment_stays_outside(self) -> None:
        with mock.patch.dict("os.environ", {"COACH_SECRET": "hunter2"}):
            out, _, _ = run("env")
        self.assertNotIn("hunter2", out)

    def test_the_practice_folder_is_fresh_every_time(self) -> None:
        before = {p: p.read_bytes() for p in bashbox.PRACTICE.rglob("*") if p.is_file()}
        out, _, _ = run("echo changed > animals.txt\nrm numbers.txt\ncat animals.txt")
        self.assertEqual(out, "changed\n")
        out, _, _ = run("head -n 1 animals.txt\nhead -n 1 numbers.txt")
        self.assertEqual(out, "cat\n42\n")
        self.assertEqual(before, {p: p.read_bytes() for p in bashbox.PRACTICE.rglob("*") if p.is_file()})

    def test_the_screen_shows_exactly_the_files_a_script_finds(self) -> None:
        out, _, _ = run("find . -type f | sort")
        self.assertEqual(out.splitlines(), sorted("./" + p for p in bashbox.files()))

    def test_endless_output_and_endless_loops_are_stopped(self) -> None:
        out, _, _ = run("yes")
        self.assertGreater(len(out), 1000)
        self.assertLess(len(out), bashbox.MAX_BYTES + 100)
        _, err, status = run("while :; do :; done", timeout=1)
        self.assertEqual(status, 124)
        self.assertIn("timed out", err)

    def test_errors_and_the_exit_status_come_back(self) -> None:
        out, err, status = run("echo one\necho two >&2\nexit 3")
        self.assertEqual((out, err, status), ("one\n", "two\n", 3))
        _, err, status = run('echo "unfinished')
        self.assertEqual(status, 2)
        self.assertIn("line 1", err)


def wrong_answers(exercises) -> list[str]:
    """Run each reference script, four at a time, and describe the ones that do not print what they should."""
    def one(e) -> str | None:
        out, err, status = run(e.answer("bash"))
        if status == 0 and not err and matches(out, e.expect):
            return None
        return f"{e.id}: printed {out!r} {err!r} ({status}), wanted {e.expect!r}"

    with ThreadPoolExecutor(4) as pool:
        return [problem for problem in pool.map(one, exercises) if problem]


class BookTests(unittest.TestCase):
    def test_every_page_is_twenty_goes_and_the_book_climbs(self) -> None:
        book = pages("bash")
        tiers = [p.tier for p in book]
        self.assertEqual(tiers, sorted(tiers, key=("beginner", "intermediate", "advanced").index))
        self.assertGreaterEqual(set(tiers), {"beginner", "intermediate", "advanced"})
        for p in book:
            self.assertEqual((p.languages, len(p.exercises)), (("bash",), 20), p.id)

    @NEEDS_BOX
    def test_every_exercise_prints_what_it_asks_for(self) -> None:
        self.assertEqual(wrong_answers([e for p in pages("bash") for e in p.exercises]), [])

    @NEEDS_BOX
    def test_what_the_page_examples_claim(self) -> None:
        # Written out by hand from the pages' own example lines.
        for code, printed in {
            'echo "Hello,   world"': "Hello,   world", "echo Hello,   world": "Hello, world",
            "echo $(( 17 / 5 )) $(( 17 % 5 ))": "3 2", "echo 17 / 5": "17 / 5",
            "ls photos/*.jpg": "photos/beach.jpg\nphotos/dog.jpg\nphotos/sunset.jpg",
            "head -n 2 animals.txt": "cat\ndog", 'grep -c "TODO" notes.txt; grep -ci "TODO" notes.txt': "2\n3",
            "wc -l < animals.txt; wc -l animals.txt": "10\n10 animals.txt",
            "sort animals.txt | uniq": "bee\ncat\ndog\nfox\nhen\nowl", "uniq animals.txt | wc -l": "10",
            "awk '{ sum += $5 } END { print sum }' server.log": "249", 'find . -name "*.png"': "./photos/cat.png",
            'a=(red green "dark blue"); echo "${a[2]} ${#a[@]}"; echo "$a"': "dark blue 3\nred",
            '[[ "order-42" =~ ([0-9]+) ]]; echo "${BASH_REMATCH[1]}"': "42",
            'f="photo.jpg"; echo "${f%.jpg}.png"': "photo.png",
            "cut -d ' ' -f 4 server.log | sort | uniq -c | sort -rn | head -n 1 | awk '{ print $1, $2 }'": "6 200",
        }.items():
            with self.subTest(code=code):
                self.assertEqual(run(code)[0].rstrip("\n"), printed)


@NEEDS_BOX
class CheckRouteTests(unittest.TestCase):
    def check(self, code: str):
        from code_coach.api import server
        from code_coach.api.schemas import WorkbookCheckRequest

        first = pages("bash")[0]
        return server.workbook_check(WorkbookCheckRequest(
            page_id=first.id, exercise_id=first.exercises[0].id, code=code, language="bash"))

    def test_the_output_counts_and_not_the_last_commands_yes_or_no(self) -> None:
        self.assertTrue(self.check("echo Hello").passed)
        self.assertTrue(self.check("echo Hello\n[[ 1 -gt 2 ]] && echo never").passed)
        self.assertFalse(self.check("echo Hullo").passed)

    def test_a_script_that_breaks_is_not_a_pass(self) -> None:
        got = self.check('echo Hello\nnosuchcommand')
        self.assertTrue(got.failed_to_run)
        self.assertFalse(got.passed)

    def test_the_screen_gets_the_practice_files(self) -> None:
        from code_coach.api import server

        shown = {f["path"]: f["text"] for f in server.workbook("bash")["files"]}
        self.assertEqual(shown, bashbox.files())
        self.assertEqual(server.workbook("python")["files"], [])


@NEEDS_BOX
class TypingAndQuestTests(unittest.TestCase):
    def test_every_line_to_type_is_real_bash(self) -> None:
        from code_coach.typing.bash_lines import BASH_BLOCKS, BASH_LINES

        for p in BASH_LINES + BASH_BLOCKS:
            with self.subTest(line=p.text):  # -n reads a script without running any of it
                got = subprocess.run(["bash", "-n"], input=p.text, capture_output=True, text=True)
                self.assertEqual((got.returncode, got.stderr), (0, ""))
        for p in BASH_BLOCKS:
            with self.subTest(block=p.text):
                self.assertEqual(run(p.text)[1:], ("", 0))

    def test_the_quest_takes_in_the_whole_book(self) -> None:
        from code_coach import quests

        got = [o.id for ch in quests.quest("bash").chapters for o in ch.objectives if o.kind == "workbook"]
        self.assertEqual(got, [p.id for p in pages("bash")])
