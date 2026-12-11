"""Versions & history: the latest version of each language, as of December 2026.

Checked against the projects' own announcements on 2026-12-10 (python.org, the TypeScript blog, Ecma, dart.dev and
flutter.dev, the Rust blog, the ISO C and C++ committees' reports, Oracle's Java release, nodejs.org, postgresql.org).
These answers go stale on purpose-built schedules: Python every October, ECMAScript every June, Rust every six weeks,
Java every March and September. Each answer says "as of December 2026" so a stale card reads as dated, not wrong;
refresh this file (and the topic's name) when a year has passed.
"""

from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="latest-versions",
        name="Latest Versions (December 2026)",
        blurb="Which version of each language is current, what it brought, and how the release trains run - dated, "
              "because these change every year.",
        order=700,
        group="Versions & history",
        questions=(
            _q(
                "What is the latest version of Python, and what did it add?",
                "As of December 2026 it is Python 3.15, released on 9 October 2026. Its headline additions are "
                "explicit lazy imports with a new lazy soft keyword (the module loads the first time the name is "
                "used, which cuts start-up time), a built-in frozendict that cannot be changed after it is made, a "
                "built-in sentinel type for telling 'no argument given' apart from None, UTF-8 as the default "
                "encoding, and a new sampling profiler.",
                "How does Python schedule its releases?",
            ),
            _q(
                "How often does Python release a new version, and how long is each one supported?",
                "Python ships one feature release a year, every October (PEP 602), so 3.14 came in October 2025 and "
                "3.15 in October 2026. Each version gets about two years of bug-fix releases and then security fixes "
                "only, for five years in all. Python 3.14, the version before the latest, made the free-threaded "
                "build (no GIL) officially supported and added template strings, the t-strings.",
            ),
            _q(
                "What is the latest edition of JavaScript's standard, ECMAScript?",
                "As of December 2026 it is ECMAScript 2026, the 17th edition, approved by Ecma International on "
                "30 June 2026. It brought no new syntax, only library additions, among them Math.sumPrecise for "
                "adding floats without drift, Error.isError, and base64 and hex conversion on Uint8Array. The year "
                "before, ECMAScript 2025 added iterator helpers, the Set methods such as union, Promise.try and "
                "RegExp.escape.",
                "Why does JavaScript get a new edition every year?",
            ),
            _q(
                "Which Node.js version should a project use as of December 2026?",
                "Node.js 26, which became the Active LTS (long-term support) line in October 2026 and is supported "
                "until April 2029. Node releases a new major line each year; LTS lines are the ones meant for "
                "production. Node 26 is also the last line on the old twice-a-year schedule: from Node 27 the "
                "project moves to one major release a year.",
            ),
            _q(
                "What is the latest version of TypeScript, and why was it a big deal?",
                "As of December 2026 the current major is TypeScript 7, whose 7.0 shipped on 8 July 2026. It is not "
                "a language change but a new compiler: the team ported the old one, written in TypeScript, to Go, "
                "and full builds run about ten times faster. TypeScript 6.0 was the bridge release that changed "
                "defaults ahead of it, and tools that drive the compiler from JavaScript had to wait for the API in "
                "7.1.",
            ),
            _q(
                "What are the latest versions of Dart and Flutter?",
                "As of December 2026, Dart 3.14 with Flutter 3.50, released together on 11 November 2026. Dart 3.13, "
                "earlier in the year, made primary constructors stable (declaring the fields in the class header), "
                "and 3.14 added dart migrate to upgrade code to the next language version. Flutter's stable version "
                "always ships with one Dart version, so upgrading Flutter upgrades Dart.",
            ),
            _q(
                "What is the latest version of Rust, and why does the number keep climbing?",
                "As of December 2026 it is Rust 1.100, released on 12 November 2026, the first three-digit minor "
                "version, which finally made the never type ! usable everywhere after about ten years. Rust ships a "
                "new stable release every six weeks from a train, so the number rises by about eight a year; big "
                "changes that would break code wait for an edition instead, the latest being the 2024 edition.",
                "What is the difference between a Rust release and a Rust edition?",
            ),
            _q(
                "What is the latest C standard, and what comes next?",
                "As of December 2026 it is C23, published by ISO as ISO/IEC 9899:2024 in October 2024. It made bool, "
                "true and false keywords, added nullptr, typeof, #embed for including a file's bytes, digit "
                "separators such as 1'000'000, and binary literals. The committee is working on the next revision, "
                "called C2y for now, and C has settled into roughly a six-year cycle (C11, C17, C23).",
            ),
            _q(
                "What is the latest C++ standard?",
                "The committee finished C++26 in March 2026, with compile-time reflection, contracts (pre and post "
                "conditions) and std::execution for asynchronous work as its headline features; as of December 2026 "
                "it is going through ISO's formal approval. The latest published standard is C++23 (std::print, "
                "std::expected, deducing this). C++ ships a new standard every three years.",
                "Why do compilers support a new standard's features one by one?",
            ),
            _q(
                "What are the latest versions of Java, and which one should a project pick?",
                "As of December 2026 the newest is Java 27, released on 15 September 2026, with G1 as the default "
                "garbage collector everywhere and compact object headers on by default. But Java 27 is a six-month "
                "release; the one most projects pick is the latest long-term support release, Java 25 from September "
                "2025. Java ships every March and September, and every fourth release (17, 21, 25) is LTS.",
            ),
            _q(
                "What are the latest versions in the SQL world?",
                "The ISO SQL standard's latest edition is SQL:2023, which added property graph queries and JSON "
                "improvements, but each database implements its own dialect. As of December 2026 PostgreSQL's latest "
                "is 19, released on 19 November 2026 (with REPACK CONCURRENTLY to rebuild tables without blocking), "
                "and SQLite is still version 3, as it has been since 2004, with a new 3.x release every few months.",
            ),
            _q(
                "How do you find out which version of a language you have installed?",
                "Ask the tool: python --version (or python3 --version), node --version, tsc --version, dart "
                "--version, rustc --version, java --version, and gcc --version or clang --version for C and C++. In "
                "SQLite run select sqlite_version(); and in PostgreSQL select version(); Knowing it matters because "
                "an answer online may use a feature newer than yours, which is the commonest reason copied code "
                "will not run.",
                "Why might two programs on the same computer use different Python versions?",
            ),
        ),
    ),
)
