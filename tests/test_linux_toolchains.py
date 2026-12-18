"""Kotlin, Swift and Common Lisp are found where Linux installs them.

The app used to look only where the Windows installs put things (kotlin-stdlib.jar in ~/toolchains, the Swift
installer's folders, an ABCL jar), so on Arch all three stayed hidden however they were installed. These tests lay
out fake installs the way the Linux packages do (Arch's kotlin: /usr/bin/kotlinc -> /usr/share/kotlin/bin/kotlinc
with the jars in /usr/share/kotlin/lib; swift-bin: swiftc with its runtime in ../lib/swift/linux; sbcl on PATH) and
check the lookups find them. Whether the decks then print their answers is the deck tests' job, run with the real
toolchains (tests/test_gotchas_langs.py -k "kotlin-deck or swift-deck or lisp-deck").
"""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from code_coach import engine
from code_coach.gotchas import toolchains


def _exe(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n", encoding="utf-8")
    path.chmod(0o755)
    return path


@unittest.skipUnless(os.name == "posix", "Linux and macOS install locations")
class LinuxLookupTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="cc-linux-tools-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        # Nothing of the real machine: PATH is only our bin folder, and ~/toolchains is empty.
        self.enterContext(mock.patch.object(engine, "_LOCAL_TOOLCHAINS", self.root / "toolchains"))
        self.enterContext(mock.patch.object(engine, "_KOTLIN_SYSTEM_LIBS", (self.root / "share" / "kotlin" / "lib",)))
        self.enterContext(mock.patch.object(shutil, "which", lambda name: self._on_path(name)))

    def _on_path(self, name: str) -> str | None:
        p = self.bin / name
        return str(p) if p.exists() else None

    def test_kotlin_stdlib_is_found_through_the_linked_compiler(self):
        home = self.root / "share" / "kotlin"
        real = _exe(home / "bin" / "kotlinc")
        (home / "lib").mkdir(parents=True)
        (home / "lib" / "kotlin-stdlib.jar").write_bytes(b"PK")
        (self.bin / "kotlinc").symlink_to(real)
        _exe(self.bin / "java")
        parts = engine._kotlin_parts()
        self.assertIsNotNone(parts)
        self.assertEqual(parts[1], home / "lib" / "kotlin-stdlib.jar")
        self.assertTrue(toolchains.available("kotlin"))

    def test_kotlin_without_its_stdlib_or_a_jvm_is_not_offered(self):
        _exe(self.bin / "kotlinc")
        _exe(self.bin / "java")
        self.assertIsNone(engine._kotlin_parts(), "no kotlin-stdlib.jar anywhere")
        home = self.root / "share" / "kotlin"
        (self.bin / "kotlinc").unlink()
        (self.bin / "kotlinc").symlink_to(_exe(home / "bin" / "kotlinc"))
        (home / "lib").mkdir(parents=True)
        (home / "lib" / "kotlin-stdlib.jar").write_bytes(b"PK")
        (self.bin / "java").unlink()
        self.assertIsNone(engine._kotlin_parts(), "no java")
        self.assertFalse(toolchains.available("kotlin"))

    def test_swift_on_path_runs_programs_with_its_runtime_on_the_library_path(self):
        usr = self.root / "swift" / "usr"
        real = _exe(usr / "bin" / "swiftc")
        (usr / "lib" / "swift" / "linux").mkdir(parents=True)
        (self.bin / "swiftc").symlink_to(real)
        found = engine.swift_toolchain()
        self.assertIsNotNone(found)
        swiftc, _env, run_extra = found
        self.assertEqual(swiftc, self.bin / "swiftc")
        self.assertEqual(run_extra, {"LD_LIBRARY_PATH": str(usr / "lib" / "swift" / "linux")})
        self.assertTrue(toolchains.available("swift"))
        # The quiz's plan builds with that compiler and runs the program with the runtime on its library path.
        folder = self.root / "run"
        folder.mkdir()
        plan = toolchains.plan("swift", folder, "print(1)")
        self.assertEqual(plan.env.get("LD_LIBRARY_PATH"), str(usr / "lib" / "swift" / "linux"))

    def test_swift_unpacked_into_toolchains_is_found_and_none_is_none(self):
        self.assertIsNone(engine.swift_toolchain())
        self.assertFalse(toolchains.available("swift"))
        _exe(self.root / "toolchains" / "swift" / "usr" / "bin" / "swiftc")
        found = engine.swift_toolchain()
        self.assertEqual(found[0], self.root / "toolchains" / "swift" / "usr" / "bin" / "swiftc")
        self.assertEqual(found[2], {}, "no runtime folder: nothing to add")

    def test_lisp_runs_on_sbcl_when_there_is_no_abcl(self):
        self.assertIsNone(engine._interpreter_for(Path("x.lisp")))
        self.assertFalse(toolchains.available("lisp"))
        sbcl = _exe(self.bin / "sbcl")
        self.assertEqual(engine._interpreter_for(Path("x.lisp")), [str(sbcl), "--dynamic-space-size", "256MB", "--noinform", "--eval", engine._SBCL_PACKAGE,
                          "--script", "x.lisp"])
        self.assertTrue(toolchains.available("lisp"))


@unittest.skipUnless(shutil.which("sbcl"), "SBCL is not installed")
class RealSbclTests(unittest.TestCase):
    """The real SBCL: a program may use any name standard Common Lisp leaves free, and an error is still an error."""

    def test_a_name_sbcl_exports_is_free_for_the_program(self):
        out, err, code = engine.run_code('(defvar word "hello")\n(format t "~a ~a~%" word (length word))\n',
                                         language="lisp")
        self.assertEqual((out, code), ("hello 5\n", 0), err)
        self.assertEqual(err, "")

    def test_compiler_notes_stay_quiet_and_errors_still_fail(self):
        out, err, code = engine.run_code('(defun f () (g))\n(defun g () 1)\n(format t "~a~%" (f))\n',
                                         language="lisp")
        self.assertEqual((out, err, code), ("1\n", "", 0))
        out, err, code = engine.run_code("(no-such-function)\n", language="lisp")
        self.assertNotEqual(code, 0)
        self.assertIn("NO-SUCH-FUNCTION", err)


@unittest.skipUnless(os.name == "posix", "the address-space cap is POSIX only")
class BuildInsideTheRunTests(unittest.TestCase):
    """C#, Zig and Odin compile inside `dotnet run` / `zig run` / `odin run`: the address-space cap meant for the
    learner's program must not fall on the compiler (each died before the program's first line)."""

    def _run(self, language, tool, code):
        if not shutil.which(tool):
            self.skipTest(f"{tool} is not installed")
        return engine.run_code(code, language=language, timeout=120)

    def test_csharp_runs(self):
        out, err, code = self._run("csharp", "dotnet", "System.Console.WriteLine(6 * 7);\n")
        self.assertEqual((out, code), ("42\n", 0), err)

    def test_zig_runs(self):
        # std.debug.print writes to stderr (the Gotchas runner reads it from there for Zig).
        out, err, code = self._run("zig", "zig", 'const std = @import("std");\n'
                                   'pub fn main() void { std.debug.print("{d}\\n", .{6 * 7}); }\n')
        self.assertEqual((err, code), ("42\n", 0), out)

    def test_odin_runs(self):
        out, err, code = self._run("odin", "odin", 'package main\nimport "core:fmt"\n'
                                   "main :: proc() { fmt.println(6 * 7) }\n")
        self.assertEqual((out, code), ("42\n", 0), err)

    def test_python_is_still_capped(self):
        out, err, code = engine.run_code("x = bytearray(2 * 1024 ** 3)\nprint(len(x))\n", language="python")
        self.assertNotEqual(code, 0)
        self.assertIn("MemoryError", err)


if __name__ == "__main__":
    unittest.main()
