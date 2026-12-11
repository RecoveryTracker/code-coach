# Code Coach

A local practice environment for learning to program by doing the same things
many times. It runs your code, checks it against answers that were worked out
independently rather than asserted, and tells you which line went wrong.

Everything runs on your machine. No API keys, no cloud calls, no account.

The method is repetition. Nothing here is "completed" — every mode counts how
many goes you have had at each item and offers you whatever you have done least
and longest ago.

### Quick start

You need **Python 3.10+**, **Node 18+** and **Git**. On Windows, in PowerShell:

```powershell
git clone https://github.com/RecoveryTracker/code-coach.git
cd code-coach
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
cd web; npm install; cd ..
.\start.bat
```

On macOS or Linux:

```bash
git clone https://github.com/RecoveryTracker/code-coach.git
cd code-coach
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
(cd web && npm install)
./scripts/dev.sh
```

The app opens at **http://localhost:5173**. After the first time, starting it is
only the last line. Each start checks GitHub first and updates itself (`scripts/dev.sh` on
macOS and Linux, the launcher on Windows) when the copy is a clean `main`. Nothing installed yet, or something went wrong? See
[Setup](#setup) below, or on Windows the step-by-step
**[SETUP-WINDOWS.md](SETUP-WINDOWS.md)**.

---

## What is in it

Twenty-five modes, all sharing one row of names at the top of every screen. Session, Typing, Workbook and Brain Drills come first; after them the modes run from easiest to hardest.

| Mode | What you do |
|------|-------------|
| **Session** | Opens on the **quest log**: goals such as "Bug bounty hunter (web)", "Python from zero" and "JavaScript from zero", each a hand-picked route through the existing material (Workbook pages, Brain Drills, Web Lab, HTML & CSS, Predict, Magnets...) in chapters from Beginner up, with ticks read from what each mode records and a Go button on the next objective. The Queue view is one queue across every practice; History shows how much of each practice you have touched and what is due to be done again |
| **Typing** | Keyboard practice — key sections, symbols, speed, vocabulary |
| **Workbook** | Pages of small exercises solved by typing. 600 pages, ~12,000 exercises, across 20 languages. Shuffle deals random exercises from a range of pages |
| **Brain Drills** | Timed quick-fire reflexes, about a minute each: what does this print, truthy or falsy, how many times does the loop run, is this line valid. In Python, JavaScript, Dart, C, SQL, TypeScript and Rust, made fresh each time, scored as a code age from 20 at your sharpest to 80 at your slowest. Shuffle mixes many drills into one round, and after a round you can retry just the ones you missed, again and again until they are all cleared |
| **Magnets** | The lines of a working program, shuffled. Put them back under the stage each belongs to. 149 puzzles: 22 Python, 28 JavaScript, 20 TypeScript, 20 Dart, 14 C, 10 C++, 19 Rust, 6 Ruby and 10 SQL |
| **Predict** | Read the code, say what it prints. 344 puzzles: 81 Python, 126 JavaScript, 17 TypeScript, 39 Dart, 25 C, 15 SQL, 16 Rust, 13 C++ and 12 Ruby |
| **Gotchas** | Quiz cards where the obvious answer is a trap, one at a time and endless. Python and JavaScript. After an answer, **Walk through it** steps the program a line at a time (every variable, what each line changed, which names are the same list, the output growing) and **Explain this code** reads every line out |
| **HTML & CSS** | Read it: what does the browser compute? 38 questions. Type it: copy the markup and watch what you typed render, 20 drills |
| **Flutter** | Read Flutter widget code and say what it builds, how it lays out, or what rebuilds after a `setState`. 16 questions in four families: the widget tree, layout, state and rebuilds, lifecycle and async |
| **Trace** | Stop a program part way and say what a variable holds, then step through and watch. 62 moments: 23 Python, 17 JavaScript and 22 Dart |
| **Errors** | A program that crashed and the message it printed. Which line, and what is it telling you? 104 of them: 22 Python, 26 JavaScript, 15 TypeScript, 22 Dart, 13 Rust and 6 Ruby |
| **Lessons** | The LeetCode patterns, taught — how to get from a question to a solution |
| **Forms** | Write a function; it is called with inputs you have not seen. 280 across 27 families, including The Odin Project's computer science section, Fix the bug, and Change it — working code and a change request, in Python, JavaScript, TypeScript, Dart, C, C++, Rust and Ruby |
| **Regex** | Write a pattern that finds the strings on one side and leaves the other side alone, run in the real engine of your language (Python's `re`, JavaScript's `RegExp` or Dart's `RegExp`). 32 tasks, from single letters to lookarounds |
| **Canvas** | JavaScript you can watch and play, written a step at a time, each step starting where the last one finished. Four tracks, 47 steps: Dodge and Breakout, two games; Farm, a drone to program on a grid of soil; and To-do, a web page built step by step, whose checks run in a real browser |
| **Farm** | A copy of the programming game The Farmer Was Replaced. Write the program that runs a drone around a farm, and spend the harvest on research, the language included: no `while` until you have bought Loops. Playable in the game's own language, Python, JavaScript and Dart |
| **Case files** | A mystery in a database. Query real PostgreSQL however you like, then answer each step. 5 cases, 20 steps, from IS NULL up to window functions. Needs the optional PostgreSQL below |
| **Web Lab** | A warm-up for Hacker101 and HackerOne: a deliberately vulnerable little shop (Bramble Books) runs on 127.0.0.1:8780 only, and 14 bugs hide flags - page source, robots.txt, headers, secrets and hidden endpoints in minified JS, cookie tampering, IDOR, client-side prices, open redirect, reflected and stored XSS, SQL injection (login bypass and UNION), path traversal. Hints one at a time; each flag unlocks why it worked, the fix, and how it shows up on HackerOne |
| **Puzzles** | Two-part puzzles: solve part one and part two changes the rules - same input, a new question, and your part-one code is still there to change. 21 puzzles, in Python, JavaScript, TypeScript, Dart and Rust (typed signatures included) |
| **Bug Hunt** | A bug report and the program it is about. Reproduce it, find the line, say what is wrong, then fix it — in that order, because the order is the skill. 116 hunts: 21 Python, 27 JavaScript, 13 TypeScript, 23 Dart, 12 Rust, 6 Ruby, 8 C and 6 C++ |
| **Tickets** | One small codebase and the team's queue of work against it: bug reports, features, a change of rules, a refactor. Each ticket starts from the code as the last one left it, and is checked on what it asks and on everything that already worked. 12 tickets in two projects: a shop's orders in Python and a team task board in JavaScript |
| **LeetCode** | 104 problems across 13 patterns, with the editor, the coach and the terminal |
| **Concepts** | About 830 interview questions that are not coding problems, filed under headings: your language, interview basics ("What is a JSON file?", data types, Big-O, Git, databases, talking about your work), memory (C, C++, garbage collection), web, systems, versions & history (the latest version of each language, and each language's story), and culture (pioneers, folklore, laws, famous bugs). One card at a time: say your answer, show the real one, mark "I had it" or "Not yet"; a List view shows a whole topic. Marks are saved, so quests can include topics |
| **Slides** | Passive tutorials you watch rather than answer: a heading, a plain explanation, a short example and what it prints, one slide at a time - step through or press Play. Made to leave running in the background: it plays on from deck to deck (Loop and Shuffle optional) and picks up where you left off. "Explain this code" reads any slide's example line by line. Python for now: 61 decks of 15 slides (915), from data types, syntax, loops, conditions and patterns through strings, slicing, unpacking, formatting, sorting, lists, dicts, functions, comprehensions, generators, classes, dataclasses, protocols, errors, gotchas, idioms, type hints, iterators, decorators, pattern matching, async, testing, regex, JSON and CSV, dates, numbers, functools, itertools recipes, statistics and pathlib to recursion, searching and sorting, Big-O, bit manipulation, two pointers and windows, binary search, backtracking, linked lists, trees, graphs, dynamic programming, heaps, stacks and queues, string and math problems and interview classics - every output checked against real Python |
| **Reference** | Cheat sheets and flashcards for the language you are in |
| **Free mode** | The editor with the exercises paused: code anything you like |

The look is a choice: the swatch button in the top bar switches the whole app between Original, Dark, Purple, Light, Northern Lights and Arcade, and remembers it per browser.

### Languages

Twenty are offered, and they are not equally finished.

- **Python, JavaScript, Dart** — everything: workbook, taught course,
  reference, and the tracer behind *Watch it run*.
- **TypeScript** — the same, apart from the tracer.
- **C, C++, Rust** — workbook, taught course, reference, and structural
  checks; no tracer.
- **SQL, PostgreSQL** — their own workbooks and runners. SQL is SQLite and
  needs nothing installed; PostgreSQL is a real server (see below).
- **Go, PHP, Lua, Ruby, Zig, Java, C#, Kotlin, Swift, Common Lisp, Odin** —
  workbook pages and typing material, added for the drill screens rather
  than for the taught course.

The language picker says what each one actually has, so nothing opens an empty
screen. Several need their own toolchain on your PATH to *run* anything — the
drills still work without it.

---

## Setup

> **On Windows?** Follow **[SETUP-WINDOWS.md](SETUP-WINDOWS.md)** — step by step
> from a machine with nothing installed, including troubleshooting.

You need **Python 3.10+** and **Node 18+**. On Windows, tick *"Add to PATH"* in
both installers, then open a **new** terminal so the change takes effect.

```bash
git clone https://github.com/RecoveryTracker/code-coach.git
cd code-coach
```

**Windows** (PowerShell; Windows PowerShell 5.1, the one Windows 10 comes with,
has no `&&`, so these are one per line)

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
cd web; npm install; cd ..
```

**macOS / Linux**

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd web && npm install
```

### Dart and Flutter

Dart is one of the three focus languages, alongside Python and JavaScript, and
it comes with Flutter. Install Flutter with Git (the official route):

```bash
git clone https://github.com/flutter/flutter.git -b stable ~/flutter   # Windows: C:\flutter
~/flutter/bin/flutter --version                                        # downloads Dart the first time
```

The app finds `dart` on your PATH, under `FLUTTER_ROOT`, or in the usual
places (`C:\flutter`, `C:\src\flutter`, `~/flutter`, `~/development/flutter`).
Without it the app still runs: every Dart exercise is left out of the lists
and the Session queue rather than offered and impossible to pass, and the
Dart tests skip.

### PostgreSQL (optional)

Everything else works without this. PostgreSQL is the one language that needs a
real server, because the things worth practising in it — `RETURNING`, `ILIKE`,
`::` casts, `ON CONFLICT`, arrays, JSONB — are exactly the ones SQLite cannot
fake.

Download the Windows or macOS **binaries zip** (no installer, no admin rights)
from [EnterpriseDB](https://www.enterprisedb.com/download-postgresql-binaries),
who publish them for postgresql.org. Put the `pgsql` folder it contains at
`.tools/pgsql`, then:

```bash
.venv/bin/python tools/get_postgres.py
```

That creates a cluster in `.tools/pgdata`, loads the sample tables and runs a
query to prove it works. It listens on **127.0.0.1:55432** — deliberately not
5432, so a PostgreSQL installed for work is never blocked by this one. Run it
again any time to reset the practice data. Undoing all of it is deleting
`.tools/pgdata`.

---

## Running it

**Windows** — double-click `start.bat`, or:

```bash
start.bat
```

**A taskbar icon (Windows)** — run this once:

```powershell
powershell -ExecutionPolicy Bypass -File tools\launch\install-shortcut.ps1
```

It puts a **Code Coach** shortcut, with its own icon, on your Desktop and in the Start menu; right-click it and
choose **Pin to taskbar**. Clicking it starts the servers if they are not running (hidden, in the background, logs in
`logs\`), waits for them, and opens Code Coach in its own window (Chrome's app mode, or Edge's). If something goes
wrong, `logs\launcher.log` says what. `tools\launch\stop.ps1` stops the servers.

**macOS / Linux**

```bash
./scripts/dev.sh
```

Either way you get the API on `127.0.0.1:8765`, the UI on `localhost:5173`, and
a browser tab. To run them by hand instead:

```bash
.venv/bin/python tools/serve_api.py
```

That runs the API on port 8765 and restarts it whenever a file under
`code_coach/` changes - a fresh process each time, which is sturdier than
uvicorn's own `--reload` (on some machines that one logs "Reloading..." and
never restarts).

```bash
cd web && npm run dev
```

> **Heads up:** the venv's Python is not the same as the `python` on your PATH.
> If you see `No module named uvicorn`, you're using the wrong one — go through
> `.venv/bin/python` (or `.venv\Scripts\python.exe` on Windows).

---

## Getting a newer version

```bash
git pull
```

The API restarts itself: `tools/serve_api.py`, which `start.bat` runs, sees
the changed files and starts a fresh server within a couple of seconds. If it
ever seems stuck - a port held by something else, say - `restart-api.bat` stops
everything and starts it again:

```bash
restart-api.bat
```

Then reload the browser tab. The UI reloads itself as files change, but a
tab that was already open can be holding an older bundle.

Reinstalling dependencies is only needed when they actually change:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

```bash
cd web && npm install
```

`git log --oneline -- requirements.txt web/package.json` says whether either
has moved since the version you had. Nothing else needs doing — your progress
lives in `~/.code_coach/` and the PostgreSQL cluster in `.tools/`, and neither
is in the repo, so a pull cannot touch them.

---

## How the checking works

The rule the whole project is built on: **the expected answer has to come from
somewhere other than the thing being checked.** A test that compares a function
with what that function returned passes just as happily when the function is
wrong.

So each mode gets its answers from a different place, on purpose:

- **Workbook** — the expected output is worked out in Python; your code is run
  by a real compiler or interpreter. Two implementations, so agreeing means
  something. The SQL and PostgreSQL pages compute from a hand-written mirror of
  the rows rather than by running the query.
- **Forms** — a reference implementation computes the answers, and a person
  hand-writes some of them at awkward inputs, because a reference can be wrong.
- **Predict** and **Trace** — the engine and the tracer are the authority on
  what a program prints or holds; the hand-written copy is what catches a
  puzzle that has stopped demonstrating its own point.
- **Errors** — both halves of the answer are the engine's own report: the
  message it printed and the line it blamed.
- **HTML & CSS** — there is no browser engine in the project, so the answers
  were measured in real Chromium by `tools/verify_css.py` and recorded with a
  hash of the exact document measured. Change a quiz without re-measuring and
  the suite fails.
- **Magnets** — marked by running what you arranged, not by comparing your line
  order with the reference, because more than one order is usually correct. The
  stage labels are subgoal labels: given rather than asked for, because that is
  what the research on Parsons problems supports.
- **Canvas** — node plays each canvas step against a stand-in canvas: so many
  frames, this key held, then a look at what happened. Any way of writing it
  that works passes. The tests hold every check to passing the step's solution
  and failing its starter and the mistakes people really make there. The To-do
  track is a web page, so its checks run in the browser, and the tests hold
  them to headless Chrome through `code_coach/canvas/dom.py`.
- **Farm** — the numbers are the game's own, from its community wiki: costs,
  growth times, ticks. The tests hold the field to the rules as the game states
  them, and every language's drone library to the same commands. Where the
  wiki is silent the value is a guess, marked as one in `data.py`.
- **Brain Drills** — each item is made fresh from a template and its answer
  worked out in Python, by modelling what the language does. The tests run the
  templates through the real runtime over many seeds (node, Python, dart, the C
  compilers, SQLite, `tsc --strict`, and rustc built both debug and `-O`), and
  the model has to agree.

### Where your work is kept

- **Code you type** — browser `localStorage`, per exercise.
- **Progress** — `~/.code_coach/student_progress.json`. Counts of goes and when,
  per item, per mode.

Clearing site data wipes typed drafts; **Save** exports anything you want to
keep.

---

## Known limits

Worth knowing before you file a bug, because these are decisions rather
than accidents.

**The HTML & CSS answers were measured in Chromium.** Every expected value
in that mode came out of a real Chromium run, recorded with a hash of the
document measured. Most are the same in any browser; a few are not — the
default font size of a `<button>` differs between Chrome and Firefox, for
instance. If a quiz marks you wrong in Firefox and you are sure you are
right, that is probably why. The rest of the app is browser-agnostic.

**Some languages need their own toolchain to run anything.** The picker
says which. Without the toolchain the drills still work — only Run does
not. Python, JavaScript and SQL need nothing beyond the setup above.

**The full test suite takes about an hour.** It executes every workbook
exercise in every language it has a compiler for. You do not need to run
it to use the app.

**PostgreSQL is opt-in** and needs a 300MB download. Everything else works
without it, and the picker will tell you the server is not there rather
than failing oddly.

**Progress is per-machine.** It lives in `~/.code_coach/student_progress.json`
and is yours — nothing is uploaded, and there is no account to make.

---

## Security

**The server executes the code in your editor.** It writes it to a temp file and
runs it as a real subprocess — no sandbox. That is the point of the app, and it
means anyone who can reach the server can run arbitrary code as you.

So it binds to `127.0.0.1` only, and rejects any request whose `Host` header
isn't localhost (that check stops DNS rebinding, which CORS alone won't). There
is no authentication, because there is nothing safe to authenticate *to*.

The wall-clock timeout and output cap apply everywhere. The CPU and memory caps
are POSIX-only, and `RLIMIT_AS` is ignored on macOS — those are guards against
runaway programs, not against attacks.

**Don't expose this to the internet** — not through a tunnel, not on `0.0.0.0`,
not "just for a friend". A secure Wi-Fi network does not help: port forwarding
routes around it, and exposed ports are found by mass scanners within minutes.
Sharing safely would mean sandboxing the executor in a container first.

**If a friend wants to try it, have them clone and run their own copy.** That is
what the app is built for — everything is local, and their progress is theirs.

---

## API

All local, `127.0.0.1:8765`.

| Method | Path | Notes |
|--------|------|-------|
| `GET`  | `/api/health` · `/api/languages` | version check; what each language has |
| `GET` · `PUT` | `/api/progress` | read / update settings |
| `GET`  | `/api/session?size=` | the next things to do, across every practice |
| `GET`  | `/api/session/history?refresh_days=` | Session's History: what you have touched and what is due again |
| `GET` · `POST` | `/api/momentum` · `/api/momentum/award` · `/api/momentum/chest` | Momentum: XP, level, streak, daily quests, the chest |
| `GET` · `POST` | `/api/typing/catalog` · `course` · `guide` · `shapes` · `drill` · `records` | Typing |
| `GET` · `POST` | `/api/workbook` · `/api/workbook/check` · `/api/workbook/draft` | pages; check an exercise; keep a draft |
| `GET` · `POST` | `/api/brain` · `/api/brain/round` · `/api/brain/shuffle` · `/api/brain/result` · `/api/brain/run` | Brain Drills |
| `GET` · `POST` | `/api/kata` · `/api/kata/check` · `/api/kata/answer` | Forms |
| `GET` · `POST` | `/api/predict` · `/api/predict/check` | Predict |
| `GET` · `POST` · `DELETE` | `/api/gotchas` · `next` · `answer` · `traps` · `run` · `user` · `user/preview` · `user/{item_id}` | Gotchas; `user` is Add a quiz I found |
| `GET` · `POST` | `/api/trace` · `/api/trace/check` | Trace |
| `GET` · `POST` | `/api/errors` · `/api/errors/check` | Errors |
| `GET` · `POST` | `/api/magnets` · `/api/magnets/check` | Magnets |
| `GET` · `POST` | `/api/puzzles` · `/api/puzzles/check` · `/api/puzzles/answer` | Puzzles |
| `GET` · `POST` | `/api/regex` · `/api/regex/check` · `/api/regex/answer` | Regex |
| `GET` · `POST` | `/api/cases` · `/api/cases/query` · `/api/cases/answer` · `/api/cases/reveal` | Case files |
| `GET` · `POST` | `/api/weblab` · `/api/weblab/start` · `/api/weblab/hint` · `/api/weblab/flag` · `/api/weblab/reset-site` | Web Lab |
| `GET` | `/api/quests` | The quest log: every quest, its chapters and objectives with done marks, the next one, and the app's language |
| `GET` · `POST` | `/api/css` · `/api/css/check` | HTML & CSS, the reading half |
| `GET` · `POST` | `/api/drills` · `/api/drills/check` | HTML & CSS, the typing half |
| `GET` · `POST` | `/api/flutter` · `/api/flutter/check` | Flutter |
| `GET` · `POST` | `/api/canvas` · `/api/canvas/answer` · `/api/canvas/check` | Canvas |
| `POST` | `/api/canvas/page` · `/api/canvas/passed` | Canvas, the To-do track: the page a step runs on; a pass the browser saw |
| `POST` | `/api/pycanvas/start` · `/api/pycanvas/step` · `/api/pycanvas/stop` | Canvas, the Python tracks: run in a child process, drawn in the browser |
| `POST` | `/api/pyweb/start` · `/api/pyweb/request` · `/api/pyweb/stop` | Canvas, the Web (Python) track: requests to your running app |
| `GET` · `POST` | `/api/farm` · `state` · `playbook` · `run` · `stop` · `code` · `file` · `unlock` · `warp` · `reset` · `welcome/claim` | Farm |
| `GET` · `POST` | `/api/bughunt` · `try` · `line` · `cause` · `fix` · `answer` | Bug Hunt: reproduce, find the line, say why, fix |
| `GET` · `POST` | `/api/tickets` · `/api/tickets/check` · `/api/tickets/answer` | Tickets |
| `GET`  | `/api/lessons` | Lessons |
| `GET`  | `/api/curriculum` · `/api/practice/current` | LeetCode: tree, active session |
| `POST` | `/api/practice/evaluate` · `check-answer` · `navigate` · `complete` · `next` · `more` · `goto-problem` · `goto-lesson` · `review` · `back` | LeetCode: the workspace |
| `GET`  | `/api/skills` | LeetCode: the skill catalogue |
| `POST` | `/api/chat` | LeetCode: the coach's tips chat, from a local FAQ |
| `GET`  | `/api/concepts` | Concepts |
| `GET` · `POST` | `/api/concepts/progress` · `/api/concepts/mark` | Concepts marks: seen / had / again per question key |
| `GET`  | `/api/slides` · `/api/slides/{deck_id}` | Slides: a language's decks; one whole deck |
| `GET`  | `/api/reference` | Reference |
| `POST` | `/api/hints` | Free mode: reminders about code that will not run |
| `POST` | `/api/explain` · `/api/visualize` | walkthrough; step-by-step values |
| `GET`  | `/api/glossary` | the glossary behind "Words used" under Explain my code |

---

## Project layout

```text
code-coach/
  start.bat                 # Windows: both servers + browser
  scripts/dev.sh            # macOS/Linux equivalent
  tools/
    serve_api.py            # runs the API; restarts it when code_coach/ changes
    launch/                 # the taskbar launcher (Windows)
    get_postgres.py         # set up the local PostgreSQL
    verify_css.py           # measure every CSS answer in a real browser
  code_coach/
    engine.py               # runs student code; timeouts and caps
    visualize.py            # the tracer
    _js_trace_runner.js     # JavaScript tracing, through Node's inspector
    _dart_trace_runner.dart # Dart tracing, through the VM service
    explain*.py             # Explain my code: one reader per language
    sql_runner.py           # SQLite, for the SQL pages
    pg_server.py            # the local PostgreSQL, started on demand
    pg_runner.py            # queries, each in a transaction that is rolled back
    languages.py            # what each language actually has
    typing/                 # keyboard drills, the typing course, personal bests
    workbook/               # 600 pages: shapes, per-language emitters, content
    brain/                  # Brain Drills: timed reflexes, scored as a code age
    kata/                   # Forms, Fix the bug, Finish the program, Predict
    gotchas/                # trap quiz cards per language, and your own
    css/                    # HTML & CSS quizzes, answers measured in Chromium
    markup/                 # HTML & CSS typing drills
    flutter/                # read Flutter widget code, say what it builds
    magnets/                # shuffled-program puzzles
    errors/                 # crashes, their messages and what they mean
    trace/                  # one moment in a program, one variable
    regex/                  # patterns, run in the language's own regex engine
    canvas/                 # games and web pages, built a step at a time
    farm/                   # The Farmer Was Replaced: program a drone
    casefiles/              # SQL mysteries, solved by querying PostgreSQL
    weblab/                 # Bramble Books, a deliberately vulnerable shop
    puzzles/                # two-part puzzles: part two changes the rules
    bughunt/                # a bug report: reproduce, find, explain, fix
    tickets/                # one codebase and the team's queue of tickets
    concepts/               # interview questions that are not coding problems
    slides/                 # watch-only tutorials
    reference/              # cheat sheets; the flashcards are drawn from them
    session/                # the cross-practice queue
    quests/                 # the quest log: routes through existing material
    momentum/               # XP, levels, the day streak, daily quests, a chest
    glossary/               # the words under Explain my code
    leetcode/               # 104 problems across 13 patterns
    systems/                # systems practice: spinlocks, ring buffers, arenas
    curriculum/             # the workspace's classes, lessons and exercises
    practice/               # the workspace: picks the next drill, scores it
    dictation/              # type-along lines, tips, the coach's chat answers
    skills/                 # the workspace's skill list and drill bank
    fundamentals/           # per-language fundamentals drills
    lessons/                # Day 01 for the CLI (the Lessons tab is leetcode/)
    progress/store.py       # atomic JSON persistence
    api/server.py           # FastAPI
  web/src/
    App.tsx                 # the shell and the mode switching
    components/ModeBar.tsx  # the row of names every screen wears
    components/             # one per mode
  tests/                    # unittest classes; pytest optional
```

---

## Develop

```bash
.venv/bin/python -m pytest -q
```

`pytest` is not in `requirements.txt` — install it with `pip install pytest`.
Plain `python -m unittest discover -s tests` also works and gives plainer
output.

Whichever you use, the suite writes to a throwaway progress file rather than
your real one. That redirect lives in `tests/__init__.py` specifically so it
does not depend on the runner: it used to be in `conftest.py`, which only
pytest loads, and running the suite under unittest silently recorded real
practice into a real progress file with everything green. `SandboxTests` in
`test_progress_migration.py` asserts it, because that failure has no other
symptom.

**The full suite takes about an hour** — it executes every workbook
exercise in every language it has a compiler for, which is over 120,000 checks.
Most changes do not need it. Useful subsets:

```bash
.venv/bin/python -m pytest tests/test_kata.py tests/test_predict.py -q
```

```bash
cd web && npm run build
```

Lint and typecheck:

```bash
.venv/bin/python -m ruff check code_coach tests tools
```

```bash
cd web && npx tsc --noEmit
```

If you add content, add the check that would catch it being wrong — and then
break it on purpose to confirm the check fails. Every mode in this project has
shipped at least one bug that a green suite was quietly ignoring.

### CLI

The original file-watch CLI still works, independently of the web app:

```bash
python -m code_coach --watch --file "/path/to/practice.py"
```
