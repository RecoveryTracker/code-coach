# Working on Code Coach

Notes for whoever builds here next - a person or an AI assistant. The README
says what Code Coach is and how to run it; this says how it is put together,
how changes get checked and shipped, and what has bitten before. PLAN.md is
an old build plan, kept for history.

## Run it

- **The taskbar launcher** (`tools/launch/`, 2026-12-03): `install-shortcut.ps1` puts a "Code Coach" shortcut
  (`code-coach.ico`, drawn by `make_icon.py` with the standard library only; the same mark is the web favicon in
  `web/public/`) on the Desktop and in the Start menu, for the user to pin. It runs `wscript launch.vbs` (no console
  flash), which runs `launch.ps1`: start each server only if its port is not listening, as HIDDEN processes not tied to
  any terminal (so they survive Claude's session ending - they used to die with it), wait for :5173 by a PORT CHECK
  (Windows PowerShell's `Invoke-WebRequest` to localhost can hang on the system proxy), then open
  `chrome --app=http://localhost:5173` (Edge, then the default browser, as fallbacks). It logs to
  `logs/launcher.log`; `stop.ps1` kills whatever listens on 8765 and 5173.
- `start.bat` starts both servers and opens the browser. The API is
  FastAPI on 127.0.0.1:8765, served by `tools/serve_api.py`, which restarts
  it whenever a file under `code_coach/` changes (uvicorn's own `--reload`
  wedges on this machine). The UI is Vite on :5173 and proxies `/api`.
- Logs: `logs/api.log`, `logs/ui.log`. "Can't reach the API" in the
  browser right after an edit is usually just the restart; reload.
- It is local only. Don't make the server listen beyond 127.0.0.1: a friend
  who wants it clones the repo and runs their own copy.

## The rules that keep it honest

- **The oracle rule.** Every expected answer comes from somewhere other
  than the code under test: worked out in Python and then run through the
  real runtime (node, dart, python, PostgreSQL, a browser) in the tests.
  Never paste a runtime's output in as the expected answer.
- **Sabotage-check new tests.** Break the thing on purpose, see the test
  fail, put it back. If a permission prompt refuses the sabotage edit, skip
  it and say so - don't route around the refusal.
- **Tests must survive growth.** A test that pins "exactly these sets" or
  "nothing comes after page N" breaks the next time content is added.
  Check subsets and "no other page uses these numbers" instead.
- **Real progress is the user's.** Tests write to a sandbox
  (`tests/__init__.py` redirects the store; every save file lives beside
  the progress file, so it follows). Clicking around the real app writes
  real progress - undo anything you record while testing by hand (Brain Drills keeps
  `~/.code_coach/brain_drills.json`).

## Shipping: the full suite, in three runs

Push only after the full suite is green. Serially it takes hours, and a background command is stopped after ~30
minutes, so it runs as THREE parallel (pytest-xdist) runs, each its own background command, started together:

| Run | What | About |
|---|---|---|
| P1 | everything except P2's and P3's files, `-n 4` | 1 h 15 min |
| P3 | the Dart-heavy files (below), `-n 2` | 1 h 45 min |
| P2 | `tests/test_workbook.py tests/test_worked_lessons.py tests/test_gotchas*.py`, `-n 4` | 2 h |

P3 is `tests/test_*dart*.py` plus `tests/test_bughunt.py tests/test_errors.py tests/test_kata.py
tests/test_language_tools.py tests/test_magnets.py tests/test_predict.py tests/test_puzzles.py tests/test_regex.py
tests/test_trace.py tests/test_typing.py` (every file that starts many `dart` processes). Why (2026-11-27): each Dart program has a 25 s
limit, and with those files in P1 at `-n 6` beside P2 the machine (4 cores, 8 threads) ran them past it - P1 failed
~115 load flakes a round and the count grew with every Dart set. Split three ways at the same 10 workers, P1 + P3
failed 46 (P1 alone 3), and the whole suite still ends with P2. P1, for example:

```text
IGN=$(for f in tests/test_gotchas*.py tests/test_*dart*.py tests/test_bughunt.py tests/test_errors.py tests/test_kata.py \
  tests/test_language_tools.py tests/test_magnets.py tests/test_predict.py tests/test_puzzles.py tests/test_regex.py \
  tests/test_trace.py tests/test_typing.py; do printf -- "--ignore=%s " "$f"; done)
pytest -q -p no:randomly -rf -n 4 tests --ignore=tests/test_workbook.py --ignore=tests/test_worked_lessons.py $IGN
```

Then re-run each run's failures SERIALLY (extract them with `grep -E "^(SUB)?FAILED" | sed` into a list) - a failure
that passes alone is load. Known load flakes: Dart programs timing out (P3), MSVC toolchain tests, the
`test_gotchas_langs.py` cleanup and timing cases, `test_workbook.py::ReferenceRunTests`. Windows Defender sometimes
quarantines a freshly built C test program (`WinError 225 ... contains a virus`): a false positive, run it again.
Do not run a helper's heavy tests while the suite runs - it roughly doubles the load flakes.

Run each with `./.venv/Scripts/python.exe -m pytest -q -p no:randomly -rf`
and save its log. Before starting, **freeze the list of files the commit
will contain** (`git status --porcelain -uall`), and stage exactly that list
at the end. That means:

- work can carry on while the suite runs, but only in files outside the
  frozen list;
- a file in the list must not change mid-run;
- never `git add -A` at the end of a run.

The test fixtures remove their own scratch folders (they used to leave one per
test in the temp directory - 190,000 of them - and every Python start scans
that folder, which added minutes to the suite). Parallel runs (`-n`) need `pytest-xdist` in the venv.

The web tests (every `*_ui.py`, `*_ts.py`, `test_momentum_view.py`... 18 files) bundle `web/src/lib/*.ts` with the
esbuild in `web/node_modules` through `tests/esbuild_cmd.esbuild_argv(NODE, ESBUILD)`: on Windows npm leaves
`bin/esbuild` as a JavaScript launcher run with node, but on Linux and macOS (the user also runs Omarchy) it is the
native program, and `node <binary>` fails with "SyntaxError: Invalid or unexpected token". Never write
`[NODE, str(ESBUILD), ...]` in a new web test (2026-12-19: that was 18 files failing every test on Linux).

## Editing on Windows

- Bash heredocs mangle backslashes. Write scripts with the editor's Write
  tool and run them, rather than inlining them in `bash <<EOF`.
- Many files are CRLF. A script that edits them should read bytes, note
  the line ending, normalise to `\n`, edit, and write back in the original
  ending.
- The Edit tool can turn ` `-style escapes into literal characters.
  Check after editing files that contain them.
- Dart through Flutter's `dart.BAT` shim can't be killed (the kill reaches
  cmd.exe, not dart.exe). Launch the SDK's real `dart.exe`
  (`engine.dart_executable()`), and kill process trees
  (`taskkill /T`).

## Content: how a new set gets in

Most modes take content as a new module plus a one-line registration:

- **Workbook pages**: `code_coach/workbook/content_<set>.py` +
  `emit_<set>.py` (shapes, `solution`, `expected_output`, `for_shape`
  complexity notes). Register in `content.py`, `__init__.py`
  (expected_output dispatch), `emit.py` (solution dispatch and
  `all_shape_ids`), `complexity.py`, and `tests/test_workbook.py`
  (`python_only` for JS-only shapes). The JavaScript book is numbered in
  order: 168-177 regex, 178-187 data, 188-197 game math, 198-207 building a
  game, 208-217 async, 218-227 planets, 228-237 bodybuilding, 238-247 Node, 248-257 music, 258-267 cooking. The Python book is numbered
  on its own: its scripting pages (pathlib, argparse, files, JSON, csv, logging,
  exit codes, http.server, asyncio) are 342-351, then web servers and HTTP (352-361), data practice
  (362-371) and machine learning from scratch (372-381: features, distance, k-NN, train/test, confusion matrix,
  linear model, least squares, gradient descent, perceptron, k-means; plain Python, no numpy; `content_pyml.py`
  deals each page's 20 rows from a fixed seed and keeps only rows `emit_pyml`'s exact-fraction oracle accepts, so
  never change a seed once answers are saved; `tests/test_workbook_pyml.py`) - the last base pages; Review pages are
  numbered after them. Concepts has the matching "Machine learning" heading (`bank_ml.py`).
- **Magnets clues** (2026-12-05; the user said the puzzles gave too few clues, then shaped the hints): each stage shows
  "· N lines" and N empty slots; **Show the output** (button or O) reveals "It should print", hidden by default on
  every puzzle (the user found it distracting up front); **Hint** (button or H) marks ONE wrongly placed magnet per
  press, top to bottom, with a red outline - it never moves a magnet or says where it goes (the user rejected
  auto-placing and pointing/glowing hints); marks accumulate until the arrangement changes; after the last mistake
  it says so ("No mistakes left among the placed lines" / "Every placed line is right; keep placing"). After a wrong
  Check each stage gets ✓/✗ by its SET of lines. The solved line names the clues used ("solved with 2 hints, output
  shown" / "with no clues"). Free orders: order inside a stage is judged only for stages with an indented line or a
  closer; flush-left stages compare as sets, so a valid alternative is never called a mistake (and Hint can be silent
  about a wrong order there - Check still decides by output). The puzzle payload carries `expect`, `sizes` and `slots`
  (each piece's intended stage and index) for this; rules in `web/src/lib/magnets.ts`, `tests/test_magnets_ui.py`.
- **Workbook Shuffle** (2026-11): the Shuffle button over the page list deals random exercises from a page range
  ("Up to where I am" = page 1 to the furthest page with a solved exercise or the current page; or any "Pages A to B").
  Rules in the pure `web/src/lib/workbookShuffle.ts` (deal: every card once per deck, no page twice in a row where
  avoidable, endless by re-dealing); `tests/test_workbook_shuffle.py`. A shuffle card starts with an EMPTY box, keeps no
  draft, and checks with `review: true`, so the server marks a pass done (and keeps that answer) but never moves "the page
  you were on" and never replaces your kept answer with a wrong attempt. Every verdict shows what the code printed.
- **Predict / Magnets / Errors / Bug Hunt**: a module per family (e.g.
  `kata/predict_jsasync.py`), added to the registry list in that package.
  **SQL Predict** (`kata/predict_sql.py`): `engine.run_code(language="sql")` is `sql_runner.run_sql`, which prints
  every statement and a SELECT as a padded table (header, dash line, rows), so each puzzle is ONE statement with its
  data inline (`WITH t(x) AS (VALUES ...)`) and `expect` is that table; `predict_check` marks a SQL guess by its rows'
  VALUES only (`predict_sql.sql_same`: header and dashes optional, alignment ignored, blank or `(no rows)` = no rows).
- **Typing**: themes in `typing/drills.py`. `BESIDE_LORE` keeps a language's
  code themes next to its lore.
- **Typing menu** (2026-12-11): ONE Drill menu (`web/src/lib/typingMenu.ts`, `tests/test_typing_menu.py`), groups
  Code (the APP's language from the top-bar picker: the language's code themes blended, `CODE_THEMES`; the default
  entry "Code" is section `code` + mode `random`), Words (section `letters`) and Keyboard basics (the rows; only
  these show a second Style menu). No Keys dropdown. Code drills hide the text picker. The deal of lines already
  served is kept in `typing_deals.json` beside the progress file (hashes, no text), so an API restart no longer
  starts it over (it used to: the dev server restarts on every edit, and the same lines kept coming back).
- **Session queue**: every source the server deals needs a key in
  `web/src/lastKeys.ts` (`tests/test_session.py` checks both sides agree).
- **Quests**: a new `code_coach/quests/quest_<id>.py` (see "Quests" below).
- **Concepts topics**: a new `code_coach/concepts/bank_<theme>.py` (see "Concepts" below).

## Canvas and Brain Drills

- **Canvas**: JavaScript (and now Python) you can watch. Tracks: Dodge, Bricks, Snake,
  Platformer, Space Rocks, Tower defense, Dungeon, To-do, Debug it (ten
  programs each with one bug to find), and From blank (five independent projects: a spec
  and a check, no starter code). `canvas/harness.js` runs in the browser preview and in node
  (`node_check.js`, with a stand-in canvas). The check plays the program:
  frames, held keys, the mouse. Each step's starter is the previous step's
  solution. To-do is different - see below.
- **Python Canvas** (`code_coach/canvas/pyharness/`, tracks "Dodge (Python)" in
  `content_pydodge.py`, "Snake (Python)" in `content_pysnake.py`, "Bricks (Python)"
  in `content_pybreakout.py`, and Space Rocks, Platformer, Tower defense, Dungeon and
  From blank (Python) in the other `content_py*.py` files). Python cannot draw in a browser, so the learner's
  program runs on the server, in a child process (`python -I -u -X utf8
  driver.py serve`), one frame per request, and `PyCanvasView.tsx` paints the
  recorded draw calls on a real `<canvas>`. The learner writes `from canvas
  import ctx, WIDTH, HEIGHT, on_frame, keys, ...` (`lib/canvas.py`: a snake_case
  `ctx`, `on_frame(fn(dt))`, `keys`, `mouse`, `on_key_down/up`, `on_click`,
  `after/every/cancel`, `now()`; dt is game seconds). Nothing is drawn in
  Python: every `ctx` call is written down as `[name, args, fill_style,
  stroke_style, {lineWidth, font, ...}]`. The protocol is JSON lines behind a
  `PY` marker (`print` is caught and returned as `logs`; stdout is the
  wire): `start {code}`, `step {frames, dt, keys, events}`, `stop`; every reply
  is `{calls, logs, error: {message, line}|null, frames, input}`, the last two
  saying whether the program still wants frames or input (neither: the page
  stops asking). Lines are the learner's own (code is compiled as `game.py`).
  A watchdog thread in the child stops a program that runs past its limit
  (2 s a step) by raising in it; if it swallows that, the child exits (code 3);
  the parent kills the process tree at limit + 2.5 s. Sessions
  (`session.py`, routes `/api/pycanvas/start|step|stop`) live in a registry: at
  most 4 (least recently used evicted), idle 60 s reaped (swept every 5 s),
  child and temp folder removed on stop, evict, idle, crash and server exit; a
  child whose server dies exits on stdin EOF, and its folder is swept (if over
  an hour old) the next time a session starts. A check (`check.py`
  `run_py_check`, dispatched by `Step.language == "python"` in
  `check_step`) runs in one child (`driver.py check`): Python statements with
  `cc` (frames, press, release, click, pointer, rects, arcs, texts, drawn,
  time), `expect`, `near`, `g` (the learner's top-level names, get and set)
  and `WIDTH`, `HEIGHT`; `random` is seeded 20260926 before the code loads.
  It is not a security sandbox - it is the learner's own Python on their own
  machine, with an empty working folder and a bare environment. **A new Python
  track**: a `content_<name>.py` of `Step(language="python", ...)`, one line in
  `canvas/__init__.py` STEPS, and a test file like
  `tests/test_canvas_pydodge.py` (solutions pass, starters fail, MISTAKES fail,
  OTHER_WAYS pass). Checks read fields with a `get()` helper so a dict or a
  dataclass both pass. Verify by hand with the in-app browser: its pane is
  hidden, so `requestAnimationFrame` never fires - stand a `setTimeout` in for
  it on the page, press Run, and read canvas pixels.
- **Python web** (`code_coach/canvas/pyweb/`, track "Web (Python)" in
  `content_pyweb_track.py`, ids `pywa-NN-name`, a Link Saver bookmarks app in 12
  steps). A step has `surface="web"` (so `Step.kind == "web"`, `language="python"`)
  and its preview is `PyWebView.tsx`, a "Try it" panel (method, path, form/JSON
  body, status line, headers, text and a sandboxed Rendered tab, a cookie jar,
  Follow for a redirect). The learner writes `from web import app, request,
  Response, json_response, redirect, abort, render, safe, escape`
  (`lib/web.py`, standard library only, on `ThreadingHTTPServer`): `@app.get/post/put/delete/patch`
  and `@app.route(path, methods=[...])`, `<name>` and `<int:id>` holes, `request`
  (`.args` first values, `.args_all` lists, `.form`, `.json` (None, or 400 for bad
  JSON), `.headers`, `.cookies`, `.body`), returns of str / dict / list /
  `(body, status[, headers])` / `Response` (`set_cookie`, `delete_cookie`),
  `@app.errorhandler(404)` (returns like a route: a bare page is 200),
  404, 405 with `Allow`, HEAD from GET, OPTIONS 204, a 500 plus the traceback
  (learner lines only) in the console; `render("$x", x=v)` escapes values unless
  `safe(...)`. The learner never calls `app.run` (a harmless note). A child
  (`driver.py serve`, `python -I -u -X utf8`, empty folder, bare env) runs the program
  as `app.py`, serves it on `127.0.0.1` port 0 and speaks `PW`-marked JSON lines:
  `start {code, limit}` -> `{error, logs, host, port, routes, pid}`, `logs`, `stop`;
  a watchdog raises in a route that runs over its 3 s (exit code 3 if ignored).
  `session.py` is `WebRegistry(PyRegistry)` (max 4, idle 120 s) and the **server**
  process makes the request with `http.client` (never following redirects, 1 MB,
  5 s): routes `/api/pyweb/start|request|stop` give `{status, reason, headers:
  [[k, v]], body, binary (base64), truncated, seconds, logs, error}`. A check
  (`check.py` `run_pyweb_check`, dispatched by `Step.kind == "web"` in `check_step`)
  runs in one child (`driver.py check`): the app on a thread and the check body in
  the main thread, over real sockets, with `cc` (`get/post/put/delete(path, form=,
  json=, body=, headers=, cookies=)`, `request`, `follow(resp)` (one hop, 303 and
  302-after-POST become GET), `jar = True` with `cc.cookies`, `logs()`), a response
  (`.status .reason .headers .text .json() .cookies .cookie(name) .location
  .content_type .snippet()`, `.expect_status(*codes, why=)`, `.expect_type(prefix)`,
  `.expect_json()`), `expect`, `near`. Checks never read the learner's names, so any
  program that behaves right passes. **A new step**: add a block to
  `content_pyweb_track.py` (the starter is the last solution, name every route the
  check asks for in the goal) and a MISTAKES / OTHER_WAYS entry in
  `tests/test_canvas_pywebapp.py`; library and session behaviour is in
  `tests/test_pyweb_lib.py`.
- **Brain Drills** (`code_coach/brain/`): timed reflex activities in Python,
  JavaScript, Dart, C, SQL, TypeScript or Rust (see "TypeScript and Rust packs" below). **The screen has no language switch of its own: it follows
  the app's language picker at the top** (`BrainDrills` takes `appLanguage` from
  `App.tsx`; `brainLanguageFor()` - pure, in `lib/brainRound.ts`, tested by
  `tests/test_brain_round.py` - maps python -> Python, javascript -> JavaScript,
  typescript -> TypeScript, rust -> Rust, dart -> Dart, c -> C, sql -> SQL (SQLite semantics), anything else
  (PostgreSQL included) -> none, and the screen then says there
  are no drills for that language yet and offers five "Switch to Python / JavaScript /
  Dart / C / SQL" buttons (`DRILL_APP_LANGUAGES`; they wrap, so 375px is fine), which
  change the app's language like the picker does). The server routes
  `/api/brain` and `/api/brain/round` still default to Python when no language is
  sent. (`LANGUAGES` = python, javascript, dart, c, sql, in that order, held in
  `items.py` with the field table `FIELDS`;
  scores kept per language, `Result.language`; the saved
  `brain_drills.json` of older versions has no `"dart"`, `"c"` or `"sql"` and still
  loads, a Dart, C or SQL round writes its `"language"` the first time), filed under
  headings on the home screen (`Activity.group`, `GROUPS`: Quick reads,
  Predict the result, Spot the problem, Remember; a language's home lists
  only its own activities and only the headings they sit under), and a "code
  age" from 20 to 80. **An activity is played in a language exactly when it
  has that language's generator** (`make` JavaScript, `make_py` Python,
  `make_dart` Dart, `make_c` C, `make_sql` SQL, with `question_*`/`blurb_*` where
  the wording differs: `Activity.languages`, `Activity.generator(language)`,
  `brain.activities_in(language)`;
  `activity_for(id, language)` raises KeyError for one it is not played in,
  and `/api/brain/round|result` answer 404): the 71 older activities have
  Python and JavaScript, the Dart, C and SQL core packs are single-language. The Code age check
  is per language: `brain.CHECK` (eval, truthy, brackets) for Python and
  JavaScript, `brain.CHECKS["dart"]` (`dart_eval`, `dart_null`,
  `dart_final`) for Dart, `CHECKS["c"]` (`c_int`, `c_printf`, `c_loop`) for C and
  `CHECKS["sql"]` (`sql_count`, `sql_null`, `sql_scalar`) for SQL, read through `brain.check_for(language)` (the
  home payload's `check`); a check's age needs its three results in THAT
  language. The original seven live in
  `__init__.py` (JavaScript) and `pythonic.py`; every other activity is a
  PACK (below). Every item is modelled by hand in Python and held to the
  real runtime in `tests/test_brain.py` / `test_brain_python.py` (the seven)
  and `tests/test_brain_packs.py` (every discovered activity). (Not called
  "Brain Age", which is Nintendo's trademark.) In a round you can go Back (Alt+Left),
  open the Questions grid and jump anywhere, and Run / Explain an answered
  question's code (`BrainTools.tsx`, `BrainPicker.tsx`). The rules live in the
  pure `web/src/lib/brainRound.ts` (tested in `tests/test_brain_round.py`):
  an answer counts once, the round ends only when every question is answered,
  and the clock stops on any answered question (reading a miss, Back, a jump
  to a finished cell). "Run it" is `/api/visualize` and "Explain" is
  `/api/explain`, both told the drill's language (`language` in the request;
  blank = the app's saved one). `round_payload` carries each item's `check`
  code, which the loop and final-value programs are built from. DART, C and SQL have no
  tracer: "Run it" is `POST /api/brain/run {code, language}` with language
  `dart` (the default), `c` or `sql` (`runBrainCode` in `api.ts`, `runsOnTheRunner()` in
  `brainRound.ts`; the Gotchas runner's `run_program(language)`:
  the SDK's real dart.exe, or the C compiler `compile_c` picks (clang here, MSVC if it is
  all there is), or the runner's SQLite driver that prints the last SELECT's rows; a bare
  environment, 5 s after the build, 64 KB; snippets up to 4000 characters; any other language
  is a 400; a compile error comes back with `compile_error` and no throwaway path). "Explain my code"
  works in all five languages (2026-11): `canExplain` / `explainSource` in `brainRound.ts` (Dart, C and SQL send the question's
  own prompt, not the wrapped program: the server wraps a fragment to run it for the output note; a Flutter drill is
  explained although "Run it" stays refused); see "Explain my code for Dart, C and SQL". The
  "Words in this question" chips ask the glossary for the drill's language: `dart` (2026-10-22), `c` and `sql`
  (2026-10-23) are full glossary languages of their own (see "Glossary"), so their drills show their chips
  with no web change, and a new pack's `concepts` are resolved in its language with no edit anywhere.
- **Slides** (2026-11-27; tab "Slides" after Concepts; `code_coach/slides/`, `web/src/components/Slides.tsx`,
  pure rules in `web/src/lib/slides.ts`): PASSIVE tutorials - you watch, you do not answer. A `Deck(id, title,
  language, blurb, slides)` of `Slide(title, text, code, output, point)`. Decks are FOUND BY FILE NAME: every
  `code_coach/slides/content_*.py` with a `DECK` (and an `ORDER` int: lower is earlier in the picker, default 100; a
  module that fails to import is skipped and named in `slides.LOAD_ERRORS`, which a test holds empty) - a new deck is a
  new file, nothing to register. Python only so far: 61 decks of 15 slides, 915 in all (2026-12-05: ORDER 10-30 the
  basics: types, syntax, loops (23), conditions (24), patterns; 44-48 slicing, unpacking, formatting, sorting; 56
  generators; 62-63 dataclasses, protocols; 96-97 pathlib, testing; 107-109 functools, itertools recipes, statistics
  and seeded random - the ONE place outputs come from real runs, since a seeded sequence cannot be worked out by hand,
  and the slide says the seed fixes them; 128-134 bits, windows, binary search, backtracking, stacks and queues, string
  and math problems. Earlier: 40-55 strings, lists, dicts and sets, functions, comprehensions; 60-95 classes, special methods, errors,
  gotchas, idioms, type hints, iterators, context managers, decorators, match and enums, scope, modules, objects and
  references, async; 100-106 collections/itertools, functional tools, regex, JSON and CSV, dates, numbers, text;
  110-127 recursion, searching and sorting, Big-O, algorithm patterns, linked lists, trees, graphs, DP, heaps,
  grids, interview classics). **JavaScript** (2026-12-10): 14 decks of 12 slides, 168 in all, the beginner-to-senior
  ladder: ORDER 10-42 basics, decisions and loops, functions, arrays, objects; 50-55 array methods, modern syntax,
  errors; 60-65 scope and closures, this and classes, async (event loop, promises, all/allSettled/race/any); 70-80
  gotchas, Maps/Sets/generators, senior patterns. Their oracle runs each slide as an ES module (`main.mjs`, so
  top-level await works) with `node`, skipped if node is missing; timers only ever decide an order, never a printed
  time. **Eight more languages** (2026-12-10), 6 decks of 12 each, ORDER 10-60 beginner to senior: TypeScript
  (`ts-`), SQL (`sql-`), Java (`java-`), C (`c-`), C++ (`cpp-`), Swift (`swift-`), Dart (`dart-`), Ruby (`ruby-`).
  How each language's slides are run lives in `tests/slide_runners.py` (a missing or too-old toolchain SKIPS):
  TypeScript = node's built-in type erasure on `main.mts` (node 23.6+, so erasable syntax only: no enum, namespace
  or parameter properties); C/C++ = `cc -std=c17` / `c++ -std=c++20` with -Wall, then run; Java = `java Main.java`
  as a compact source file (`void main() { IO.println(...); }`, Java 25+); Swift = `swift main.swift`; Dart =
  `dart run main.dart`; Ruby = `ruby main.rb` (never p/inspect a Hash: its format changed in 3.4); SQL = the app's
  own `sql_runner.run_sql` on the sample users/orders tables, so slides show exactly what SQL mode's Run prints
  (including its "-1 row(s) affected." for CREATE/BEGIN). Each language must open with a `<prefix>-basics` deck. A
  new language = `content_<lang>_*.py` files plus a runner in `slide_runners.RUNNERS`; an unknown one fails loudly. Routes: `GET /api/slides?language=` (`{decks: [{id,
  title, blurb, count}]}`, an empty list - never an error - for a language with no decks) and `GET /api/slides/{id}`
  (the deck, with the language's colouring rules as `syntax`; 404 for an unknown id). Like Brain Drills the screen
  follows the app's language picker; a language with no decks shows "No slides for <X> yet" and a "Switch to Python"
  button. **The oracle rule**: every slide's `output` is worked out by hand, and `tests/test_slides.py` runs every
  slide's code with the real Python (`-I`, a scratch folder) and requires stdout == output + "\n" - deterministic code
  only (no time, randomness, input, files; print `sorted(set)`, never a set). Autoplay is OFF by default; a slide
  stays `slideDurationMs` = (2500 ms + 300 ms a word of text and point + 700 ms a code line + 1200 ms if there is
  output) / speed, speeds 0.5/0.75/1/1.5/2 (kept in localStorage `code-coach:slides-speed`), and the output panel
  fades in 1000 ms / speed after the code. It is made to be left running in the background: autoplay PLAYS THROUGH -
  after a deck's last slide it fetches the next deck in picker order and keeps going (a "Next deck: <title>" line on
  the last slide); **Loop** (default off, `code-coach:slides-loop`) wraps from the last deck to the first, otherwise it
  stops at the end of the last deck; **Shuffle** (default off, `code-coach:slides-shuffle`) picks a random deck not yet
  seen this session (`nextDeckId(order, current, {loop, shuffle, seen, rng})`, pure, tested with a seeded rng);
  **Resume** (`code-coach:slides-resume`) reopens the deck and slide you were on, paused, with "Picked up at ..." (a
  deck that is gone falls back to the picker). Every storage access is in try/catch. Keys (`keyAction`): right arrow
  and Space next, left arrow back, P play/pause; ignored while typing or with Ctrl/Alt/Meta; any manual step pauses
  autoplay; each press is applied with a functional state update (`pressTarget`), so several presses in one tick each
  move one slide. **Explain this code** (button under the example, or E): sends the slide's code to `/api/explain` in
  the deck's language and shows the reader's summary, rows, output notes and Words used chips (the `explain-*` styles
  of workspace.css); opening it pauses autoplay, a new slide closes it, and it asks once per slide.
  `tests/test_slides_ts.py` also holds the Python reader to the first and last example of every deck.
  `prefers-reduced-motion` turns the slide-in and the fade off. `tests/test_slides_ts.py` runs `slides.ts` in node.
  Not part of the session queue (no `lastKeys.ts` entry) and awards no Momentum.
- **Brain Drills Shuffle** (2026-11; `brain.make_shuffle` / `shuffle_payload`, `GET /api/brain/shuffle?language=&groups=`,
  `tests/test_brain_shuffle.py`): one round of `SHUFFLE_COUNT` (16) questions from many activities of the language, under
  the home-screen headings ticked on the Shuffle card (chips; all by default; remembered per language in localStorage
  `code-coach:brain-shuffle-groups:<language>`; never none). Show-then-hide activities (Variable Recall) are left out;
  never the same activity twice in a row. Each item carries `activity`, and `Round` reads the question, kind, choices,
  Run it, Explain context, "Words" chips and Momentum key from THAT activity (`cur`); the round itself is played under
  the stand-in `shuffleActivity()` (id `shuffle`, no activity may take it). The result posts activity `shuffle` with
  `activities` (each question's): kept under "shuffle" in `brain_drills.json`, counts for the stamp, its own best in the
  home payload's `shuffle`, never part of a Code age check; its age is the usual formula against the AVERAGE par/slow of
  those activities (`shuffle_age`). A saved Shuffle round resumes like any round, but `staleReason` also drops it when a
  question's activity is gone or its pick choices changed.
- **Brain Drills resume** (`web/src/lib/brainResume.ts`, tested by `tests/test_brain_resume.py`): a round in progress
  survives leaving the tab (App mounts a mode only while it is open, so leaving unmounts `BrainDrills`) and a page
  reload. One snapshot per LANGUAGE (a Python round and a Dart round are separate), kept in a module-level Map
  (tab switches) and `localStorage` key `code-coach:brain-round:<language>` (reloads, a new window, the app closed and
  opened again; every access in try/catch. It was `sessionStorage` until 2026-12-17, which one browser tab owns, so the
  user lost a round half done when they came back in another window).
  It holds the activity, the SAME generated questions (never refetched), the Momentum round id, the Code age check
  chain (`checkId/checkLeft/checkAges`), every answer and mark, the question you are on, the typed text, and the
  clock as a number of seconds (rebuilt with `clockFromElapsed`: time away is not counted, paused again on an answered
  question). `Round` saves on every state change, the typed text after 300 ms, `pagehide` and unmount; nothing is saved
  during the 3-2-1 or before the questions load. Coming back to the tab resumes straight away (a layout effect in
  `BrainDrills`, first language only) with no countdown and a 3 s "Picked up where you left off"; any other time the
  home screen shows a "Resume <Activity> - question 7 of 16" button (e.g. after the language picker). Leaving during
  Variable Recall's "Remember these" shows it again from the start; leaving while answering does not show it again.
  Not kept: a Done screen (finishing a round clears the snapshot, so a check left between rounds starts over; the
  rounds already posted stay posted), an open Questions grid, Run it / Explain output. Finishing, Quit and Escape clear
  the language's snapshot; starting another activity replaces it; a failed result post re-saves the finished round so
  Finish can be tried again. A snapshot is dropped silently when older than 12 hours, corrupt, another version, or its
  activity is gone / not played in that language / no longer fits (more questions than the activity asks, a pick answer
  that is not one of its choices, a later check activity gone). Momentum is not paid twice: `brain_item` keys are
  `<activity>:<roundId>:<index>` and the round id is saved; `brain_round` and `check_age` fire only at the end.
- **Brain Drills retry** (2026-11-28; the user asked for "a button to retry the misses until complete"): a finished
  round with misses offers "Retry the N you missed" (primary, Enter) on its done screen - during a Code age check with an
  activity still to go, "Next" stays primary and Retry is secondary. A retry round plays the SAME item objects that
  were missed, in their original order (a Shuffle item keeps its own activity: question, tools, Words chips; Variable
  Recall shows its values again first), and its done screen offers "Retry the N you still missed" until "All cleared -
  cleared in K tries". A retry is PRACTICE: `Round` with `practice` never posts a result (no code age, history or check),
  makes no Momentum `award` call, and saves/clears no resume snapshot (leaving mid-retry returns to the home screen).
  Pure rules in `brainRound.ts`: `missedIndices`, `retryItems`, `retryLabel`, `retryOutcome` (tests/test_brain_round.py
  `RetryRules`).
- **Brain Drills review** (2026-12-06; the user asked for a way to look over the correct answers after a round, behind
  a button so it never opens by itself): both done screens (`Done`, `RetryDone`) have "Review answers (R)" (the R key
  toggles it, "Hide review (R)" when open; Escape closes the review before it goes home; Enter keeps its primary
  action). The list is every ANSWERED question in question order, right and wrong: the question text from the item's
  own activity (Shuffle), "You were shown" for Variable Recall, the prompt, a mark, your answer against the right one
  and the why. `Round` hands it to `onDone` as a 5th argument from the pure `reviewOf(state, items)` in `brainRound.ts`
  (`tests/test_brain_round.py` `ReviewRules`); the `done` / `retryDone` screens keep it as `review`. Not saved anywhere.
- **Brain Drills packs** (how a new activity gets in; the Reading Pack in
  `pack_reading.py` is the model). Add `code_coach/brain/pack_<name>.py`
  exposing `ACTIVITIES: tuple[Activity, ...]` and touch nothing else:
  `brain._discover()` imports `pack_*.py` by name, sorted, after the
  originals; a pack that fails to import (or has a duplicate id, or an
  activity with no generator at all) is skipped, recorded in
  `brain.LOAD_ERRORS` and fails `test_every_pack_imports_cleanly`. An
  `Activity` (`items.py`) carries its languages (`make` JavaScript, `make_py`
  Python, `make_dart` Dart - at least one, a Dart-only activity passes
  `make_dart=` and no `make`; `question_py`/`blurb_py`/`question_dart`/
  `blurb_dart` where the wording differs), `kind` "type" or "pick" (two
  `choices`, left key first), `par`/`slow` seconds per item (look at the existing ones),
  `group`, `concepts` (plain lowercase words: the glossary resolves each one,
  per language, to an entry by id, term or aka - so this is the one place the
  mapping lives, and no glossary edit is needed. A word nobody has written an
  entry for shows up in `tests/test_glossary.py`'s unresolved-concepts test;
  add it as a `terms_brain_*.py` entry) and `oracle="value"`. Build a generator with
  `_model.Pool([template, ...])`: a template is `(rng) -> Item`, or a table
  row from `_model.row(fmt, answer, why, check=...)` with `$a $b $c $d $n
  $w $v $k $x` holes; a pack wants >= 25 templates per language (the Reading
  Pack has >= 40 for Python), and the tests run every template. **Answers are
  modelled by hand** with the helpers in `_model.py` (`fdiv/fmod` by counting,
  `py_slice`, `js_slice`, `py_show`, `js_show`...), never by asking the
  runtime. The oracle (`OracleTests`, both languages, every template and
  many seeds) runs `item.check` - or the prompt when `check` is blank - and
  compares the printed value of its LAST line with `item.answer`; yes/no and
  raises items build a `check` that prints "yes"/"no" (`yes_no_py/js`,
  `raises_py/js`, or a snapshot comparison as Mutate or Copy does). The same
  convention drives "Run it" (`runnableFor` in `brainRound.ts`: the
  default case prints `check` or the prompt; `error` runs the snippet and
  whether it raises is the answer). Rules the shape tests enforce: no
  repeats in a round, prompts <= 220 characters and 10 lines, answers short,
  non-empty, no stray spaces, Python says True/False/None and JavaScript
  true/false/null/undefined, and a Python prompt never looks like
  JavaScript (no `;`, `let `, `null`). Traps: node prints an array of more
  than 6 items in grouped columns (`js_show` refuses one); never print
  inside an item (Run it shows all of stdout); the oracle runs JavaScript in
  a bare `vm` context, so no `structuredClone`/`setTimeout`; avoid `is` on
  ints and strings in Python; `-0` is a real JavaScript answer. Helper
  modules start with `_` so they are not mistaken for packs.
  **Dart packs** (`pack_dartcore.py` is the model; its templates are
  `_dartcore_*.py`, its models `_dart_model.py`, which sits beside
  `_model.py` and is never mixed into it): build the generator with
  `Pool([...])` of `_dart_model.D(fmt, answer, why)` templates (holes
  `$a $b $c $d` ints 2-9, `$n` 10-40, `$w $v` words, `$k` 1-3, `$x $y $z $f
  $e` letters, `$h` 2/4/5/8, `$s1..$s5` capital letters; **Dart's own `$`
  interpolation is written `$$` in a template**, and an explanation never
  contains a `$`), answers worked out with `show`/`ddiv`/`dmod`/`tdiv_`/
  `fixed`/`DSet`/`DIter`... (Dart prints a list `[1, 2]`, a map `{a: 1}`, a
  set `{1, 2}`, an Iterable such as `xs.map(f)` in ROUND brackets, strings
  bare, `2.0`, `true`, `null`). **The item convention**, one rule shared by
  the oracle (`tests/dart_oracle.full_program`), "Run it" (`dartProgram` in
  `brainRound.ts`, held equal by `tests/test_brain_round.py`) and the
  `check` field: the program is `check` or the prompt; if it mentions
  `main(` it is a complete program (classes, `Future<void> main() async`...),
  else it is the body of `main` and its last line is printed when it is a
  bare expression (not `print(...)`, not ending in `;` or `}`); local
  functions are fine in a body, classes and `await` need a complete program.
  `oracle` names how the real dart's printed lines become the value: `value`
  (one line), `lines` (glued together: Async Order's letters) or `error` (a
  fine/error pick: it does not compile or it throws). **The Dart oracle** is
  batched (`tests/dart_oracle.py`): every body-style item is a function of
  one library, every complete program its own library (so two items may both
  declare `class Dog`), `main.dart` runs them one by one in a Zone that
  captures `print` and drains the event loop with zero-duration timers, one
  `dart run` per activity (~2 s per 1500 items; never `Future.delayed` with a
  real duration, a Windows timer tick is 15 ms); an item that does not
  compile is named by file and line and removed, the rest still run.
  `tests/test_brain_packs.py` picks a new Dart pack up with no edit; run just
  it with `-k "Dart"`. Dart on this machine is 3.7 (Flutter 3.29): no dot
  shorthands; type inference traps are real (`fold(0, (s, x) => s + x)` inside
  `print(...)` fails to compile, `Future(() => throw 'x').catchError(...)`
  throws an ArgumentError: the oracle catches both).
  **C packs** (`pack_ccore.py` is the model: group "C core", ids `c_*`, 8 activities of 42-56
  templates; templates are `_ccore_numbers.py`, `_ccore_text.py`, `_ccore_flow.py`, the model `_c_model.py`).
  Build the generator with `Pool([...])` of `_c_model.C(fmt, answer, why)` templates and pass
  `make_c=` (a C-only activity, `oracle="value"`). **Write the C in a RAW string** (`r'printf("%d\n", $a);'`):
  holes are `$a $b $c $d` ints 2-9, `$n` 10-40, `$m` 50-99, `$u` 200-250, `$u2` 50-120, `$big`
  30000-60000, `$k` 1-3, `$h` 2/4/5, `$s` 3-15, `$pw`, `$hx $hy` (hex digits) and `$hxv $hyv`,
  `$x $y` letters, `$X`, `$w $z` words, `$L $i $j $f` (length, positions and a letter of `$w`), `$r` 0/1,
  `$q` 0-2; `T(*lines)` joins lines, `PF("%d", "expr")` is `printf("%d\n", expr);`. A model function may
  `raise Retry` to pick new parameters (`fixed()` does for a rounding tie). **The item convention**
  (shared by the oracle, "Run it" - `cProgram` in `brainRound.ts`, whose `C_HEADERS` a test holds equal to
  `c_oracle.HEADERS` - and `check`): `stdio.h stdint.h string.h stddef.h` are always included and an item never
  writes `#include`; the program is `check` or the prompt; if it mentions `main(` it is a COMPLETE program
  (globals and helper functions, then `int main(void)`), else it is the BODY of `main`; it PRINTS ITS OWN ANSWER
  with `printf` and the answer is its output with the whitespace at both ends cut off (so a padding question
  prints `|  42|`, never `  42`). The model (`_c_model.py`) has `CType`/`V` values with C's promotion and usual
  arithmetic conversions, wraparound, truncating `/` `%`, shifts and bit ops, `cfmt` (printf: `%d %i %u %x %X
  %o %c %s %f %%`, flags `-+ 0#`, width, precision, `*`, `%zu`), `fixed`, `strcmp_sign`, `c_strchr`...
  **Portable C only** (what the Gotchas C cards follow, enforced by `c_oracle.lint` with the shared
  `tests/test_gotchas_c.BANNED`, and by the sanitizer run): no undefined behaviour (signed overflow, out of
  bounds, `x++ + x`, over-wide shifts, `%d` for an `unsigned`), nothing implementation-defined (plain `char`
  above 127, right shift of a negative, `sizeof(long)`, `%p`, string-literal identity, order of evaluation of
  arguments), nothing random or timed, no `malloc`; `int` is 32 bits and `long long` 64 here. Chained
  comparisons (`a < b < c`) are a clang ERROR: do not write them. **The C oracle** (`tests/c_oracle.py`) is
  batched like Dart's but builds three ways: every body item is `static void iN(void)` in ONE `batch.c` (a
  `#line 1 "itemN.c"` names the item and the line in every compiler message), every complete program is its own
  translation unit (file-level names made `static` by `isolate()`, `main` renamed) compiled 8 at a time, a
  generated `main` calls the items between `@@S<id>@@`/`@@E<id>@@` markers and survives a crash or a hang
  (the item is named and skipped, the rest run), and the whole batch is built with clang `-O0 -fsigned-char`,
  clang `-O2 -funsigned-char` and MSVC `/Od` (when Visual Studio is installed): the three must print the same
  or the value is `BUILDS DIFFER: ...`; a third check builds with `-fsanitize=undefined` (recovering, so one
  run names every item with undefined behaviour). Strict flags `-std=c11 -Wall -Wextra -pedantic`; warnings are
  kept per item and only `BENIGN_WARNINGS` (test_gotchas_c) plus `BRAIN_BENIGN` (the traps themselves:
  `xor-used-as-pow`, `missing-braces`, `logical-not-parentheses`, `bool-operation`) may appear. An item that does not compile is named by
  file and line and removed; `tests/test_brain_packs.py` runs ALL C activities in one batch (every template on 6
  seeds + 12 rounds, ~2000 programs: ~60 s for the three builds and the sanitizer) and picks a new C pack up
  with no edit: `pytest tests/test_brain_packs.py -k "COracle or CShape or CAndSql"`. **To check ONE pack while writing it**: `.venv/Scripts/python.exe -m tests.brain_check ccore` (a pack name, an activity id or a prefix such as `c_loop`; shape rules, the oracle on every build, the warning lint and the sanitizer for C, the oracle for SQL; `--seeds N`; exit 1 on any problem). Traps found: `i3_main` has no
  implicit `return 0`, so `isolate()` adds it; two complete programs both defining `counter()` clash at link time
  without `static`; a pack file holding `printf("%d\n"...` must not go through a shell heredoc (the backslashes).
  **TypeScript and Rust packs** (2026-11; `pack_tscore.py`, group "TypeScript core", ids `ts_*`, and
  `pack_rustcore.py`, group "Rust core", ids `rs_*`; 8 activities each). Pass `make_ts=` / `make_rs=` (fields
  `question_ts/blurb_ts`, `question_rs/blurb_rs`), templates `_tscore_*.py` / `_rustcore_*.py` built with
  `_ts_model.TS(fmt, ans, why)` / `_rs_model.RS(...)` over the C pack's `P()` holes (TypeScript's own `${}` is `$${}`
  in a template). **The item convention** is C's: the program is `check` or the prompt and PRINTS ITS OWN ANSWER
  (`console.log` / `println!`), the answer is its output with the ends trimmed. TypeScript is a MODULE of top-level
  statements (`export {};` is added by `tsProgram` and `ts_oracle.full_program`, so a top-level `const name` never
  clashes with the DOM library), compiled with "Run it"'s flags (`--strict --target es2020 --module commonjs`): ES2020
  library (no `.at()`, `replaceAll`, `Object.hasOwn`), no node typings, no async (the oracle does not run the event
  loop), console.log prints node's inspect. Rust is the body of `fn main()` unless it mentions `fn main(` (`rustProgram`,
  `rust_oracle.full_program`). `oracle` is "value" or "error": a fine/error pick (`choices=("fine", "error")`,
  `ts_compile` "Does tsc Accept It?", `rs_borrow` "Borrow Check") where "error" means it does not compile OR it throws
  / panics. Rust answers are compared EXACTLY (`sameAnswer`, like C: `{:?}` quotes and padding are the question);
  TypeScript forgives like JavaScript. Code age checks: `ts_eval ts_narrow ts_compile`, `rs_eval rs_own rs_borrow`.
  **The oracles**: `tests/ts_oracle.py` writes every item as its own `itemN.ts` (so two may declare `interface P`), ONE
  `tsc` program (errors named `itemN.ts(line,col): error TSxxxx`, the rest still emitted), ONE node process loading the
  emitted files in turn with console.log captured through `util.format` (a hang is named and skipped).
  `tests/rust_oracle.py` makes every item a module of a crate (`mod iN { pub fn main() {...} }`, a complete program's
  `fn main(` made `pub`), crates of 220 built in parallel; items that do not compile are found with
  `rustc --emit=metadata` (the borrow checker runs: borrow errors only show once type errors are gone, hence a loop),
  then each refused item is checked ON ITS OWN; the clean crate is built debug (overflow checks) AND `-O` (what "Run it"
  builds, overflow wraps), each item runs in `catch_unwind` between markers, and the two builds must print the same
  (else `BUILDS DIFFER`: an implicit overflow). `#![allow(warnings)]`; deny lints stay errors. Run them with
  `pytest tests/test_brain_packs.py -k "Typed or TypeScriptOracle or RustOracle"`, or one pack with
  `-m tests.brain_check tscore` / `rustcore`. Rust has a glossary of its own (`terms_rust_*.py`, see "Glossary"), so a
  Rust drill shows "Words in this question"; TypeScript's words are JavaScript's, through the glossary's alias. Both
  have "Explain" (`canExplain`): TypeScript through JavaScript's reader, Rust through `explain_rust.py`. A TypeScript
  prompt may hold a template literal: `${...}` is written `$${...}` in a template (`_tscore_templates.py`), and the
  shape rule allows `${` in TypeScript prompts only (any other `$` is still an unfilled hole).
  **SQL packs** (`pack_sqlcore.py`: group "SQL core", ids `sql_*`, 8 activities of 40-80 templates;
  templates `_sqlcore_rows.py`, `_sqlcore_joins.py`, `_sqlcore_funcs.py`, the model `_sql_model.py`). Pass
  `make_sql=`, `oracle="value"`. A template is a plain function `(rng) -> Item` wrapped by `fit(f)` (which re-rolls
  an item over 220 characters / 10 lines, or one that `raise Retry`s, e.g. a tie where the answer must be unique);
  build the script with `Tbl(name, [(col, type)], rows)` (`.lines()` is `CREATE TABLE ...;` and
  `INSERT INTO t VALUES (1,'a'),(2,NULL);`) and `sql_item(tables, query, answer, why)`; the answer is a Python
  value, a list of row tuples, or text. **The item convention**: the prompt IS the whole script ending in the
  query asked about (`check` is blank), "Run it" runs it through the runner's SQLite driver, and the
  value is what that driver prints for the LAST statement that returns rows: columns joined with `|`, rows with
  `; `, NULL as `NULL`, text bare, an integer as digits, a real as Python's `repr` (`2.0`, `0.30000000000000004`).
  An answer is ONE value (a number, a word, `NULL`; avoid lists and answers with quotes). **C and SQL answers are compared
  EXACTLY** (`sameAnswer` in `brainRound.ts`: only the spaces at the ends are forgiven; Python, JavaScript and Dart still
  ignore case and quotes), so `%x` against `%X`, the spaces of `|  42|` and `UPPER('a')` are real questions; a query that returns no rows prints nothing and is never
  an answer. SQLite semantics, not PostgreSQL's (`7 / 2` is 3, `x / 0` is NULL, NULLs sort first, `LIKE` ignores
  ASCII case, `ROUND` gives a real); SQLite here is 3.45 (window functions, `NULLS LAST`, `IIF` fine). The model
  (`_sql_model.py`) is a tiny relational one: tables are lists of tuples, `None` is NULL, a condition returns
  True/False/None (`t_and t_or t_not eq gt between in_list not_in like`), `where` keeps only True rows,
  `count_star count_col count_distinct sum_ avg_ min_ max_ group order_by cross inner left_join
  row_number rank_dense running_sum` (the default window frame includes a row's PEERS) `sql_div sql_mod sql_round
  concat substr instr coalesce nullif type_of`. **The SQL oracle** (`tests/sql_oracle.py`) runs each script in a
  FRESH in-memory database through Python's sqlite3 (a loop, ~0.3 ms an item, 14000 items in 4 s) and renders the
  last SELECT's rows like the driver; a test holds the in-process renderer to the real driver on a sample from every
  activity. Run just it with `pytest tests/test_brain_packs.py -k "Sql"`, or one pack with `-m tests.brain_check sqlcore`.
- **Flutter pack convention** (Dart-language activities about WIDGETS; `pack_flutterlayout.py`, group "Flutter layout",
  ids `fl_*`, is the model). An activity passes `make_dart=` and `oracle="flutter"`, and **its id must start with
  `fl_`** (the browser's `runnableFor` refuses "Run it" for `fl_*` with "Flutter widgets cannot run here: this answer was
  measured with Flutter itself"; `tests/test_brain_packs.py` holds id prefix == oracle). The oracle is `tests/flutter_oracle.py`
  (`flutter_values([(prompt, check)...])`, `run_batch`): ONE generated `testWidgets` per item, ONE test file per batch
  (up to 800 items; Flutter starts a process per file), `flutter test --no-pub --reporter json`, results read from the
  `@@iN@@value` lines the tests print; a compile failure is mapped by file and line to its item, removed, and the batch
  re-run (`COMPILE ERROR: ... (line 2 of the snippet)`), a Flutter error or throwing check is `ERROR: <first line>`,
  never an exception. The throwaway project is `%TEMP%/code_coach_flutter_brain/fq` (hand-written pubspec + `flutter
  pub get --offline`, made once, shared; each run uses its own folder inside it, so two test processes can run at once;
  separate from test_flutter_questions' project). **The item convention**: `Item.prompt` = a `// width of b` comment
  line (what to measure) + the widget EXPRESSION (no `;`); the host is NOT in the prompt: the view is exactly **400 x 300**
  logical pixels at devicePixelRatio 1.0, the expression is the root widget under `Directionality(ltr)` and gets TIGHT
  400 x 300 constraints (a root `SizedBox(width: 200)` is still 400 wide: a lesson, not a bug), all of
  `package:flutter/material.dart` is in scope; `Box('a', w: 100, h: 40)` is a `SizedBox(key: ValueKey('a'), ...)`, 50 x 50
  unless said; any widget may carry `key: Key('id')`. Every activity's blurb says "400 x 300" and "Box(" (a test holds it).
  `Item.check` = the measurement, a Dart expression evaluated after `pumpWidget`: `w(id) h(id) x(id) y(id)` (size and
  top-left in screen coordinates), `r(id) b(id)` (right and bottom edge), `count(finder)`, `overflowed` (did a RenderFlex
  report an overflow?), anything in flutter_test; `{y('a'), y('b')}.length` counts rows. A check containing `await` or
  `return` is the body of `(tester) async {...}` (tap, `pump`, `return find.text('x').evaluate().length;`), and a prompt
  with top-level classes (a column-0 `}` line) is its own library (classes first, the widget expression after the last
  `}`; two items may both declare `class Counter`). Numbers print as an integer when whole (`120`) else Dart's way
  (`96.5`); a bool prints `true`; an unexpected Flutter error (overflow stripes nobody asked about) is the result
  `ERROR: ...`, so a position question must not overflow. **The model**: `_flutter_model.py` has the node classes (BoxN,
  SizedN, PadN, AlignN, ConstrainedN, UnconstrainedN, AspectN, FractionalN, ContainerN, FlexN + Expanded/Flexible/Spacer,
  StackN + PositionedN, WrapN) that both PRINT Dart (`render`, width 78, lists hugged) and LAY OUT by the render objects'
  rules (`host(root)` -> rectangles, `ctx.overflow`), plus `item(root, id, prop, topics)` (builds the comment, answer,
  check and an explanation from the nodes' own notes), `fit(template)` (re-rolls until the prompt is <= 220 characters
  and 10 lines and the answer whole; a template may `raise Retry`) and `named`. A new Flutter pack needs only NEW files
  (`pack_<x>.py`, `_<x>_*.py`); a pack of state/lifecycle questions writes its own `Item`s with a class in the prompt and
  an `await tester.tap(...)` check, with no model needed. **Running it**: `pytest tests/test_brain_packs.py -k Flutter`
  (~30 s: 2200 items from every flutter activity in ONE `flutter test`, about 7 s to compile + ~10 ms an item; each
  further flutter pack adds its items to that same run), `-k "FlutterShape"` for the instant checks. Flutter here is 3.29.1
  (Dart 3.7). Traps found: a child-less `Container` and a Wrap in a Row (unbounded width) behave very differently from
  what they look like - the model implements both; the oracle caught an unintended `RenderFlex overflowed` in a
  padded-Column position question.

## Glossary ("Words used": the vocabulary under Explain my code)

Built 2026-10-21 because "Explain my code" said what each line does but never what *falsy* or *scope* means. The
package `code_coach/glossary/` is plain data plus a matcher; `/api/explain` adds a `words` list to EVERY reader's answer
(Python, JavaScript, ...) in the handler, once - never inside `explain.py` or `explain_js.py` (a test greps for that). The same `WordsUsed` component (`web/src/components/WordsUsed.tsx`, rules in
the pure `web/src/lib/words.ts`, `styles/words.css`) is rendered under every explanation: `ExplainPanel` (coach strip and
Free mode), `BrainTools`, and the Workbook and Forms (`Katas.tsx`) walkthroughs. On a MISSED Brain Drills question,
`QuestionWords` shows a quiet "Words in this question" line of chips that open the same cards.

```text
code_coach/glossary/
  entry.py            Entry (frozen dataclass) + the writers: py(...), js(...), dart(...), c(...), sql(...), both(...)
                      (= all3: up to five languages, one dict each)
  terms_values.py     truthy/falsy/boolean, types, numbers, strings, mutable/immutable, reference
  terms_basics.py     expression, operator, precedence, variable, scope, syntax, brackets, import...
  terms_flow.py       condition, comparison, short-circuit, branch, loops, index/slice, exceptions, recursion
  terms_functions.py  function, parameter/argument, return, closure, callback, class, generator, async...
  terms_python.py     None, list/tuple/dict/set, range, ==/is, f-string, comprehension, lambda, self...
  terms_javascript.py null/undefined/NaN, ==/===, template literal, arrow function, this, promise, event loop...
  terms_brain_*.py    the vocabulary of the Brain Drills packs (added 2026-10-21, ~85 words per language):
                      strings (whitespace, split, join, format, padding, ascii, palindrome...), collections
                      (set operations, min/max, sorting, stable sort, key function / comparator, swap, step, map/
                      filter/reduce in Python, enumerate in JS), functions (default and keyword arguments, mutable
                      default, side effect, call stack, late binding, block scope, shadowing, nested loop,
                      for-else, flag), classes (attribute/property, class vs instance attribute, static and class
                      method, inheritance, override, super, MRO / prototype chain, isinstance / instanceof, string
                      representation), logic (logical operators, De Morgan, truth table, bitwise, shifts, masks,
                      chained comparison, leap year, FizzBuzz, primes, division), errors (runtime error, error
                      message, TypeError / NameError / ReferenceError / IndexError..., traceback, line number, bug)
  terms_dart_*.py     DART, the third language (added 2026-10-22; Dart ids are letters only, kebab-case):
                      core (null safety: null, ?, !, ??, ?., ??=, late, final/const/var, type promotion, dynamic;
                      numbers, bool, String, List/Set/Map, record, enum, typedef; ~/ % (never negative), cascade,
                      spread, collection if/for, is/as; functions: named/optional/required/default parameters,
                      =>, closures, callbacks), types (class, constructors incl. named/factory/const/initializing
                      formals, getters, inheritance/override/super, abstract, implements, mixin, extension, generics,
                      toString, ==/hashCode, identical, private _names, patterns, switch statement/expression,
                      when, if-case, sealed), async (Future, async/await, then/catchError, Stream, async*/sync*,
                      event loop, microtask, isolate; try/on/catch/finally/rethrow, Exception vs Error,
                      FormatException, RangeError, StateError, TypeError, stack trace; interpolation, raw strings,
                      StringBuffer, RegExp, split/join/replace/padding/format; Iterable laziness, map/where/fold,
                      sort/compareTo, reversed, toList; import), basics (the everyday words in Dart form so the packs'
                      concepts resolve: expression, variable, scope, closure, recursion, loops, conditions,
                      short-circuit, index, slice, length...)
  terms_flutter.py    FLUTTER (it is Dart, so these are Dart-glossary entries): widget, StatelessWidget,
                      StatefulWidget, State, build, BuildContext, setState, lifecycle/initState/dispose, widget keys,
                      widget vs element tree, InheritedWidget/Theme/MediaQuery, ValueNotifier/ChangeNotifier/
                      ListenableBuilder, FutureBuilder, runApp, const widgets, hot reload; layout: constraints,
                      tight/loose, Row/Column, main/cross axis, flex, Expanded/Flexible/Spacer, Container, SizedBox,
                      Center/Align, Stack/Positioned, Wrap, AspectRatio, ConstrainedBox, overflow, ListView(.builder),
                      GestureDetector, InkWell, TextField/TextEditingController, Form/validator, Navigator, Route,
                      MaterialApp, Scaffold, Text. Most have NO example (a widget cannot run in plain `dart`).
  terms_c_*.py        C, the fourth language (added 2026-10-23; ~137 words): core (integer types, fixed-width, signed/
                      unsigned, two's complement, promotion, usual arithmetic conversions, casts, overflow, `/` and `%`
                      truncation, floating point, char/ASCII, sizeof/size_t, limits.h, undefined vs implementation-
                      defined behaviour, truthiness, comparison, assignment, ++/--, precedence/associativity,
                      short-circuit, ?:, comma, side effects, sequence points, bit operators/shifts/masks, hex/octal/
                      binary, const/volatile), text (printf and its specifiers/width/precision, escapes, strings as
                      char arrays, the terminator, strlen vs sizeof, strcpy/strncpy/strcat/strcmp/strchr/strstr/memcpy/
                      memset/memcmp/snprintf/puts, ctype, atoi/strtol, buffer overflow), memory (arrays, decay, 2-D,
                      pointers, &, *, NULL, pointer arithmetic, `**`, void*, const pointers, dangling, malloc/free,
                      structs, ->, designated initialisers, compound literals, padding, unions, enums, typedef,
                      function pointers, callbacks, qsort, swap, segfault), flow (loops, break/continue, switch and
                      fallthrough, if/else, functions, parameters, pass by value, prototypes, main, recursion, call
                      stack, scope, locals/globals/static, storage duration, shadowing, extern, headers, #define,
                      #x/##, #if), more (the words later packs added: truncation, out-parameter, end pointer, linked
                      list, buffer, byte, strtok)
  terms_sql_*.py      SQL (SQLite's SQL), the fifth language (~89 words): query (SELECT, alias, DISTINCT, WHERE, AND/OR,
                      NULL, three-valued logic, IS NULL, COALESCE/NULLIF, LIKE/GLOB, IN/NOT IN-with-NULL, BETWEEN,
                      COUNT/SUM/AVG/MIN/MAX, GROUP BY/HAVING, ORDER BY/LIMIT/OFFSET, joins, subqueries, EXISTS,
                      UNION/UNION ALL/INTERSECT/EXCEPT), funcs (CASE, integer division, %, ROUND, string functions,
                      SUBSTR 1-based, INSTR, ||, CAST, typeof, type affinity, boolean, window functions: ROW_NUMBER/
                      RANK/DENSE_RANK/PARTITION BY/running total/LAG/LEAD, CTE, recursive CTE, dates), data (tables,
                      INSERT/UPDATE/DELETE, upsert, OR REPLACE/IGNORE, constraints, PRIMARY KEY/UNIQUE/NOT NULL/CHECK/
                      DEFAULT/FOREIGN KEY, ALTER TABLE, views, transactions, rollback, savepoints, triggers, indexes,
                      rowid, AUTOINCREMENT), more (FILTER, GROUP_CONCAT, changes(), COLLATE, ISO dates)
  terms_rust_*.py     RUST, the sixth language (2026-11-26; ~105 words, ~490 rule checks): core (integers, casts, wrapping/checked
                      arithmetic, overflow, floats, char vs u8, let/mut, shadowing, expressions, if/loop/while/for,
                      labeled break, macros), ownership (move, Copy, clone, borrowing, &mut, the borrow checker,
                      lifetimes, Box/Rc/RefCell, drop), types (struct, enum, impl, self, traits, dyn, generics, derive,
                      Option/Result, match, if let / let else, ?, unwrap, panic), data (String vs &str, formatting,
                      slices, Vec, maps and sets, VecDeque, iterators, closures, collect, fold). Every example runs
                      through tests/rust_oracle.py (debug and -O must agree), and every rule is a program in
                      `tests/glossary_rust_checks.py` (`RUST_RULE_CHECKS`: expected output, `CE` = rustc refuses it,
                      `PANIC`), which with `RUST_NOT_ORACLE_CHECKED` partitions the ids (tests/test_glossary_rust.py).
                      Blanking: `//` and nested `/* */`, raw strings `r#"..."#`, byte strings, char literals - but a
                      lifetime `'a` stays code.
  contexts.py         CONTEXTS: the seven ORIGINAL Brain Drills activities -> the words they always teach, plus
                      concepts_for(): every other activity's `concepts`, read lazily from code_coach.brain
  __init__.py         the loader (terms_* found BY NAME), find_words, lookup, resolve, context_words, words_for_context, payload
```

- **An entry** teaches one word in one language: `id` (kebab-case, unique per language), `term` (shown), `definition`
  (1-2 plain sentences, 300 characters at most, no word that is not itself defined), `rules` (short bullets), `example` +
  `out` (a small program in THAT language and exactly what it prints), `see` (ids in the same language), `aka`
  (other spellings for lookup), `detect` (regexes), `priority`. A word that means the same in both languages is written
  once with `both("id", "Term", "definition", python=dict(rules=..., example=..., out=...), javascript=dict(...),
  dart=dict(...))` (alias `all3`), which makes one separate entry per dict, so a rule can never leak across languages.
  Use `py(...)` / `js(...)` / `dart(...)` for one language. The Dart files use `dart(...)` with the same ids as Python's and
  JavaScript's for the everyday words (`loop`, `closure`, `scope`...), so a drill's `concepts` resolve in all three; the
  Python and JavaScript spellings of a Dart idea are `aka` (`optional chaining` -> `null-aware-access`, `tuple` ->
  `record`, `lambda` -> `anonymous-function`, `f-string` -> `string-interpolation`, `isinstance` -> `type-check`,
  `keyword argument` -> `named-parameter`, `floor division` -> `truncating-division`, `truthy`/`falsy` -> `boolean`
  (Dart has none), `self` -> `this`). Keep an aka on ONE entry (a test lists no two entries answering to a spelling the
  packs use). A Dart example is a BODY of `main` unless it mentions `main(` (the Brain Drills convention), so
  `print(...)` every line you show; `padding` is one card with a string sense and a Flutter sense on purpose (both
  packs use the word).
- **Adding a term** is one more `*both(...)` / `*py(...)` / `*js(...)` in a `TERMS` list (or a new `terms_<theme>.py`
  with `TERMS = [...]`: nothing to register). Then run `pytest tests/test_glossary.py`.
- **The oracle rule applies to examples AND rules.** Every example is run for real (python, node) and must print
  exactly `out`; the Truthy/Falsy `counts_false` / `counts_true` lists are run through `bool()` / `Boolean()`, the prose
  rule that lists the falsy values is parsed and run too, and the hand-written claims in the test (not read from the
  entries) are checked against the language. **Dart examples all run in ONE `dart run`** (`tests/dart_oracle.run_batch`),
  and every Dart RULE that can run is a program in `DART_RULE_CHECKS` (name = `"<entry id>: the claim"`, a program, the
  expected output or `CE` = "does not compile"; ~190 of them, e.g. `-7 % 3` is 2, `~/` truncates, `[1] == [1]` is false,
  a `const` list throws on `add`, `identical`, null-aware operators, record equality, microtask-before-event order,
  `rethrow` keeping the stack trace, a sealed switch missing a case not compiling); a test requires >= 80% of the Dart
  language words to have one. **Flutter rules** are held to real Flutter by `FLUTTER_CHECKS` (one `flutter test`,
  `tests/flutter_oracle.py`: flex split, Padding, Center loosening, Stack/Positioned, Row/Column overflow, ListView
  laziness, setState vs a plain field, lifecycle order, const widgets not rebuilt, keys, controller, Form.validate,
  Navigator push/pop, ValueNotifier vs ChangeNotifier); the Flutter words with NO check are named in
  `NOT_ORACLE_CHECKED` (widget, StatelessWidget, StatefulWidget, State, build method, BuildContext, widget/element tree,
  InheritedWidget, Theme, ChangeNotifier (only its notify count is checked, under ValueNotifier), ListenableBuilder,
  FutureBuilder, runApp, hot reload, layout, Route, InkWell, Text, ListView): their rules are well-known documented
  Flutter behaviour, and a test makes the list and the checks partition the Flutter ids. The rules of the `terms_brain_*` files are backed by `RULE_CHECKS` in the
  test (one small program per claim, e.g. `sorted` stability, `str.index` raising, JS `replace` changing only the first
  match, `Math.max()` being `-Infinity`, the leap-year rule against `calendar.isleap` / `Date`, De Morgan over all
  four inputs, primes against a sieve): add a line there when you add a runnable rule. Write a rule only if you can say how a test would catch it being false.
  Keep every rule language-correct: Python's empty list is falsy, JavaScript's is truthy; `%` takes the sign of the
  right side in Python and the left in JavaScript; `round(2.5)` is 2 but `Math.round(2.5)` is 3.
- **C and SQL are held to the real compilers and SQLite the same way.** A C example is the BODY of `main` unless it
  mentions `main(` (the four Brain Drills headers are always in front; a complete program may `#include` more), and all
  of them run in ONE batch through `tests/c_oracle.py` on every build it has (clang -O0 signed char, clang -O2 unsigned
  char, MSVC /Od): the builds must agree, so a card never depends on plain `char`, `sizeof(long)` or an address. A SQL
  example is a whole script whose LAST row-returning statement is printed as the Gotchas SQL driver prints it
  (`a|b; c|d`, NULL as `NULL`), in a fresh in-memory SQLite (`tests/sql_oracle.py`); the transaction, savepoint and
  foreign-key examples are also run through the real driver. Rules are backed by `C_RULE_CHECKS` (name =
  `"<entry id>: the claim"`, a program, the exact output - or `CE` = clang refuses it (MSVC accepting it is tolerated),
  `STOPPED` = it crashes, `DIFFER` = the builds disagree: plain `char`), `C_WARNING_CHECKS` (a rule that promises a
  warning, e.g. `if (y = x)` -> `-Wparentheses`) and `C_UB_CHECKS` (undefined behaviour named by clang's sanitizer: signed
  overflow, an index out of bounds, `/ 0`, an over-wide shift; and unsigned wraparound is NOT reported), and by
  `SQL_RULE_CHECKS` (scripts; an expected value starting `ERROR` is a prefix; a statement written `/*E*/ INSERT ...`
  may fail without ending the script - used to show that a failing multi-row INSERT adds nothing). Tests make
  the checks and `C_NOT_ORACLE_CHECKED` / `SQL_NOT_ORACLE_CHECKED` partition the ids: today the only C word without a
  measured rule is `volatile` (what it forbids the optimiser cannot be seen in a portable program) and every SQL word
  has one. Traps found: clang refuses a chained comparison `a < b < c` (a card shows `(a < b) < c`), `isalpha` and
  friends return a non-zero value that is not 1, `ALTER TABLE ... ADD COLUMN ... NOT NULL` is accepted on an EMPTY
  table, a window function cannot sit inside an aggregate, `SUBSTR(s, 0, 2)` is one character, and a `;` inside a
  `--` comment is not a statement end (so the `/*E*/` marker is a block comment).
- **Detect hygiene.** A regex must never backtrack without end: `(?:[ \t]+[^\n]*\n?)*?` (an OPTIONAL newline after a
  `[^\n]*`) once hung `find_words` on a class with a few methods - use `[ \t]+\S[^\n]*\n` for "one more indented line".
  A test feeds a 40-method class and 300-line loops through every pattern. Generic words (`sum`, `state`, `counter`,
  `character`, `bug`...) carry no `detect` or a priority <= 50, and a test checks that plain snippets (`x = 5`,
  `if x > 3`, a one-method class...) wake none of the `terms_brain_*` cards.
- **Matching** (`find_words(code, language, context=None, limit=8)`): context words first (all of them, in the
  context's order), then the entries whose `detect` regexes hit the code - run on the code with comments removed and
  string contents blanked, so a word inside a string is not code (a pattern starting `raw:` sees the code as written) -
  sorted by `priority` (high first) then first appearance; never more than `limit`, no word twice. An unknown language,
  junk or empty code: `[]` or just the context's words, never an error. `language_for` maps
  `typescript` to JavaScript; `dart`, `c` and `sql` are languages of their own (`postgresql` is NOT `sql`: the SQL
  glossary is SQLite's); any other app language has no glossary yet, so `words` is empty. Strings are blanked by each
  language's own rules: Dart (`//` and `/* */`, raw `r'..'`, triple quotes, `'` and `"`), C (`//`, `/* */`, `"..."` and
  `'c'` with backslash escapes; a `#define` or `#include` line is CODE, so the macro words are found), SQL (`--`,
  `/* */`, `'text'` with `''` inside, and `"identifiers"`, so a column called "select" wakes nothing). **SQL detect
  patterns start with `(?i)`** (keywords are case-insensitive) and **every `.{n}`-style gap in a pattern is bounded**
  (`[^;\n]{0,60}`, never `[^\n]*`): a test feeds both languages 20 adversarial strings (`i++ ` x 5000, `select ` x 4000...).
- **Contexts** (what a Brain Drills activity always teaches, shown first by `find_words` and as the "Words in this
  question" chips). The ORIGINAL seven keep their hand-written ids in `contexts.CONTEXTS` (eval: expression, evaluate,
  operator, precedence; truthy: truthy, falsy; loops: loop, iteration, off-by-one, range (Python only); trace: variable,
  assignment, reassign; brackets: bracket, balanced, nesting; recall: variable, value, assignment; syntax: syntax,
  syntax-error, token, keyword). EVERY OTHER activity (every pack) is DERIVED, with no glossary edit: its
  `Activity.concepts` are plain lowercase words, and `glossary.resolve(language, word)` turns each into an entry per
  language - `lookup` first (id, term or aka), then ignoring case, hyphens, spaces and a plural (`type coercion` ==
  `type-coercion`, `tostring` == `toString`, `closures` == `closure`; an id beats a term, which beats an aka). A concept a
  language has no word for is skipped for that language (JavaScript has no `range`, Python no `tostring`); order is
  kept, no word twice. The brain package is imported lazily inside `contexts.concepts_for`, so the glossary never
  imports it at import time (a test holds that). `tests/test_glossary.py` checks, for every activity and each
  language it is PLAYED in (`Activity.languages`: a Dart-only activity is skipped for Python and JavaScript, and
  `/api/glossary?language=dart&context=fl_flex` answers the Dart/Flutter words: Dart concepts are resolved in Dart only), that
  the context is non-empty (>= 2 words when the activity lists >= 2 concepts), and
  `test_concepts_that_resolve_in_no_language_the_activity_is_played_in_are_few_and_visible` fails (naming the words) when
  an activity has more than `MAX_UNRESOLVED_PER_ACTIVITY` concepts that no entry answers to IN A LANGUAGE IT IS PLAYED IN (a
  Dart activity is judged by the Dart glossary alone, so a Dart pack author's new word needs a Dart entry or an `aka` on one;
  today every Dart/Flutter concept of every pack resolves in Dart, and so does every C and SQL concept of every
  pack in its own language - the packs' loose spellings are `aka`: `address` -> address-of, `sorting` -> qsort in C but
  order-by in SQL, `truncation` has a card of its own, `padding` is the printf width card with a note on struct padding,
  `replace` -> OR REPLACE, `rename` -> ALTER TABLE, `filter` -> the FILTER clause). The original seven are not played in Dart, C or SQL: their
  hand-kept ids are only required in Python and JavaScript. **Teaching a pack author's new word** = writing
  the entry in a `terms_brain_<theme>.py` (or any `terms_*.py`) with the word as its id, term or an `aka`; a word that
  genuinely exists in only one language is fine - prefer a counterpart under the same word when there is one
  (`nonlocal` -> JS closure, `keyword argument` -> JS options object, `method resolution order` -> JS prototype chain,
  `isinstance` <-> `instanceof`, `self` -> `this`). `BrainTools` passes `activityId` as `context`; every other caller
  passes nothing.
- **API**: `POST /api/explain` takes an optional `context` and answers `words: [{id, term, language, definition, rules,
  example, example_output, see_also: [{id, term}], counts_false, counts_true}]` (the other fields are unchanged; a language
  with no explainer - PostgreSQL - still answers `ok: false` "no reader yet", and the handler adds `words` whenever the
  language has a glossary: one `find_words` call, nothing language-specific);
  `GET /api/glossary?language=&term=&context=` gives one word (id, term or alias), a context's words, or the whole
  language, and never an error (unknown means `[]`). "See also" chips jump to a card already on screen or fetch the word.
- **Not yet**: other app languages (C++, Go...; PostgreSQL deliberately maps to nothing), the Workbook/Predict
  modes passing a `context` of their own, a syntax-error-aware match (Free mode with a typo shows the words of the code,
  not "syntax error"), (Dart, C and SQL now have readers, so their "Words used" show under
  Explain everywhere, Brain Drills included). A C or SQL card that is a drill concept needs no web change; a new
  C/SQL pack needs no glossary edit unless it uses a word nobody has an entry or an `aka` for (the unresolved-concepts
  test then names it).

## Explain my code for Dart, C, SQL and Rust

Built 2026-11 (the language ranking is Python, JavaScript, Dart, C, SQL, so the button had to work in all five). Three readers,
no cloud AI and no new dependency, each returning the same dict as `explain_js` (`ok, summary, lines [{line, depth, source, text}],
output_notes, error_note`; the handler adds `words` once):

```text
code_coach/explain_expr.py      tokenizer + precedence-climbing parser for ONE C-family expression (Dart and C), and `say()`
code_coach/explain_common.py    `read_pieces`: code -> statements/headers/arguments that know what they are nested in
                                (a stack of ( [ { frames; modes stmt | arg | cont | pp), FALLBACK text, run notes
code_coach/explain_programs.py  `wrap(language, code, context)`: THE one place a fragment becomes a runnable program
code_coach/explain_dart.py      Dart + Flutter widget code (`explain_dart(code, run=True, context="")`)
code_coach/explain_c.py         C (`explain_c`), printf specifiers read one by one
code_coach/explain_sql.py       SQLite SQL: own tokenizer, statements -> clauses, a small expression parser
code_coach/explain_rust.py      Rust (2026-11-27; `explain_rust`): its own tokenizer (lifetimes vs 'a', raw/byte
                                strings, nested comments), piece splitter, expression/pattern/type/format readers;
                                tracks which names own a String/Vec/Box so `let t = s;` is called a MOVE; FACTS held to
                                rustc by tests/test_explain_rust.py (claims + EXTRA programs); 100 % coverage of the
                                Rust drills, glossary examples and Gotchas cards
tests/explain_corpus.py         the acceptance corpus + coverage / alignment / never-raises helpers
```

- **How a line is read.** Dart and C go piece by piece (a piece = one statement, header or argument that starts on a physical
  line; `Column(children: [` is one piece, its brackets auto-closed to be parsed). SQL goes statement -> clause: a row sits on the
  line where the clause (or the select item, JOIN, VALUES tuple, column definition, extra AND/OR line) starts, and subqueries /
  CTEs / view bodies / trigger bodies get their own rows one level deeper. A piece nobody reads gets the row
  "A line this reader does not break down yet." - never a guess. `_read_rows(code)` returns `(rows, lines, fallback lines)`
  and is what the coverage test counts.
- **Rules that state facts** live in each module's `FACTS` and are held to the real toolchain: a claim is written
  `` `EXPR` gives `VALUE` `` (Dart, SQL) or `` `printf(...)` prints `OUT` `` (C) and the test runs every one in `dart`, the C
  oracle (clang -O0/-O2, MSVC) or SQLite and compares; the facts that are not one expression (`final` reassignment, `late`,
  switch fall-through in C, the macro parenthesis trap, LEFT JOIN + WHERE, `DELETE` with no WHERE...) are programs in each test's
  `EXTRA`, and a test fails for a fact with no check. **Write a new rule sentence with a claim in it, or add an `EXTRA` case.**
  Each rule sentence is shown once per explanation.
- **Output notes** (why the output looks like this): the code is run for real with `gotchas.runner.run_program` after
  `explain_programs.wrap` (Dart: the body of `main` unless it mentions `main(`, a bare last line printed - the same rule as
  `dartProgram` and `tests/dart_oracle.full_program`; C: the four headers + body of `int main(void)` unless `main(` appears, a
  program with its own `#include` as it is - `cProgram`, `c_oracle.full_program`; SQL: the script, the driver prints the last
  SELECT's rows). Tests hold the wrapper equal to the oracles and to the browser's functions; "Run it" still sends what
  `brainRound.ts` builds (unchanged). Time: the program gets 3 s (+ the compiler's allowance); measured here Dart about 1-2 s,
  C 0.8-1 s, SQL 0.1-0.2 s; a run that exceeds it is a note, never an exception, as is a missing toolchain. A compile error is
  `error_note` ("It does not compile: line 3: error: ...", the lines the wrapper added taken off, no temp path), a runtime error
  "It stopped with an error: ...", a program that prints nothing gets no output note. **Flutter widgets are never run**
  (`is_flutter`: `package:flutter`, widget class names, or a drill id `fl_ / fs_ / fw_`): the note says "Flutter widgets cannot run
  here". A multi-clause SELECT also gets the evaluation-order note (FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT).
- **Wiring**: `ready` has `explainer` for dart, c, sql and rust (`languages.py`); `_explain_with` dispatches to the readers (Dart gets the
  drill's `context` for Flutter detection); PostgreSQL still answers "no reader yet", and the sentence is built from the
  languages that have the capability ("Explain my code works in Python, JavaScript, Dart, C and SQL so far"). The readers never
  mention the glossary (a test greps).
- **Coverage today** (non-structural lines with a specific row; closing-brace / comment-only lines are not rows): Dart 99.9 % of
  5,989 Brain Drills lines, 95.1 % of 595 Gotchas lines, 100 % of 8,951 Workbook lines; C 100 % / 100 % / 100 % (3,937 / 904 /
  15,301); SQL 100 % / 100 % / 100 % (2,493 / 423 / 2,559). The test needs >= 90 % per corpus and prints the 15 commonest
  fallback shapes. What still falls back: a Dart statement that starts with a literal (`{(1, 2)}.length`), `?[` null-aware
  index, a continuation line that begins with `.join(`, object-pattern declarations. A control-flow statement that a rule fails
  to read is NOT counted as a call (it falls back), so dropping a rule drops the coverage test.
- **Not oracle-checked** (stated, but nothing runs them): the plain-English meaning of each Dart/C type word, "a pointer to ...",
  what `ON CONFLICT ... DO UPDATE`, triggers, views, savepoints and `ALTER TABLE` rows say beyond their keyword, the CREATE TABLE
  column notes, widget/lifecycle descriptions (`initState`, `build`, `StatelessWidget`), the label / `goto` / enum-constant
  rows, and which operators the rows spell as words. The truth tests cover only the `FACTS` sentences.

### HTML and CSS: Explain the code and Hint (Styles, "Read it")

Added 2026-12-16 (the user found the first quiz unreadable without knowing HTML/CSS). `code_coach/explain_web.py`
reads a quiz's markup and stylesheet into rows `{source, depth, text}`: one per tag, text run, rule (its selector in
words) and declaration (`ELEMENTS`, `ATTRIBUTES`, `PROPERTIES`, value notes for units, colours and shorthands).
`css.HINTS` holds one hint per family: what to look at and the rule to apply. Both ride on each quiz in `/api/css`
(`explain`, `hint`) and open before answering (`Styles.tsx`: Hint, Explain the code; blue while open). **They must
never answer the quiz**: no computed values, no claim about how the parser repairs markup (HTML rows are indented as
WRITTEN, and the screen says so on parser questions), no weight for `:where()`, a capitalised tag described as written.
`tests/test_explain_web.py` holds every piece of every quiz to a row, every tag and property used to a written meaning,
and the rows and hints to not containing the expected value (it caught "Opens a div" answering "Tags shouted in
capitals"). A new quiz using a new tag or property needs an entry in `ELEMENTS` / `PROPERTIES`. The meanings are prose,
not oracle-checked.
**Type it** has "Explain the code" too (`explain_drill`, `explain` on each `/api/drills` drill, rows shown by
`WebExplainRows.tsx`, shared with Read it). Not a quiz, so its rows may say what the code does (`@media`, custom
properties, `repeat(auto-fit, minmax())`); the test holds every drill's tags and declarations to a written meaning.

## Gotchas (the "<Language> Quiz" feed: 21 languages)

Built 2026-10-19 for Python, JavaScript and C; opened to every language the app can run on 2026-10-20 (mode id
`gotchas`, tab "Gotchas" after Session/Brain Drills in `ModeBar.tsx`, branch in `App.tsx`). An endless feed of trap
questions, one at a time: a short program on a dark card with a glowing "Rust Quiz" title in the language's own
accent colour, four answers (click, 1-4 or A-D), instant right/wrong, the one-line trap and a plain "Why", a **Run
it** button, **Walk through it** (Python/JavaScript/Dart: the tracer's steps as frames - the next line marked, what the
line before changed, "a and b are the same list", printed-so-far from the Python runner's per-step `out`, ending on its
`final` variables; arrows step while focus is inside it), **Explain this code** (/api/explain), **Next** (Enter, Space, right arrow), a streak ("5 in a row"), "Deck: 34/80 seen", and a language
switch (see "The picker"). It is not part of the session queue (no `lastKeys.ts` entry).

```text
code_coach/gotchas/
  langs.py       THE REGISTRY: one Lang per language (see below) + Syntax for the colourer
  toolchains.py  how to build and run one program per language (engine's toolchain lookup) + availability probes
  runner.py      run_program()/run_twice(): throwaway folder, bare env, no stdin, 5 s run, 15 s build, 64 KB
  __init__.py    DECKS, found BY NAME: content_<stem>, content_<stem>2, 3...; available_languages(), languages_payload()
  content_*.py   the cards. python=content_py/py2/py3 (324), javascript=content_js/js2/js3 (264), c=content_c (116);
                 every other language is content_<id>.py (+ content_<id>2.py...) - 3 seed cards each so far
  items.py       Item; make("rust") builds a card (ids are <prefix>-<slug>: py-, js-, c-, cpp-, rs-, cs-, kt-...)
  store.py       GotchaStore: picking, answering (+ confidence and note), the Daily 5, My traps, the user's cards;
                 gotchas.json / gotchas_user.json
  user.py        'Add a quiz I found': run, check, build the options (any language)
web/src/lib/gotchas.ts          streak, keys, deck line, language choosing (quick buttons, filter, arrows), accent hue
web/src/lib/codeColors.ts       the syntax colourer; knows no language by name, takes the server's Syntax
web/src/lib/gotchaWalk.ts       Walk through it: tracer steps -> frames (changes, shared objects, printed so far, the end)
web/src/components/Gotchas.tsx, GotchaLangMenu.tsx, GotchaAdd.tsx, GotchaTraps.tsx, GotchaCode.tsx, GotchaWalk.tsx; styles/gotchas.css
tests/test_gotchas_langs.py     the one parametrised file: registry, loader, shape of every card, the oracle, routes
tests/test_gotchas_store.py     serving, answering, the Daily 5, user cards, routes
tests/test_gotchas_confidence.py  confidence, notes, scheduling offsets, My traps (store and routes)
tests/test_gotchas_ts.py        the browser-side rules in node (keys, wording, sorting) and the stylesheet's contrast
tests/test_gotcha_walk.py       the runner's `out`/`final` and the walk-through's frames, on real traces
```

### The registry (`gotchas/langs.py`)

`LANGS` is the display order: Python, JavaScript, TypeScript, C, C++, Java, C#, Go, Rust, Dart, Kotlin, Swift, Ruby,
PHP, Lua, Zig, Odin, Common Lisp, SQL (SQLite). Each `Lang` has: `id`, `name`, `title` ("Rust Quiz"), `prefix` (card id
prefix), `ext`, `module` (the content file stem when it is not the id: python `py`, javascript `js`), `syntax` (keyword,
type and constant sets, comment and string syntax; served to the browser in `/api/gotchas`), `banned` (regex + reason
pairs: patterns a built-in card may not contain, so the answer is the same on every machine and every run), `check`
(a free-form extra test, e.g. Go: ranging over a map needs a sort), `notes` (one paragraph of portability advice for card
writers - read it before writing a deck), `reads_input` (a regex for stdin reads, refused in user cards), `raises`
(whether a card may end in an uncaught error: Python and JavaScript only), `output_on_stderr` (Zig: `std.debug.print`
writes to stderr, so on a clean exit the runner reports stderr as the output) and `missing` (the words for a missing
toolchain). `toolchains.available(id)` is the probe: it rides on the engine's cached PATH lookups (`engine._which`, 60 s),
so a language whose toolchain is missing is simply not offered.

### How a language is run (`toolchains.plan`)

`runner.run_program(language, code)` writes `snippet.<ext>` in a throwaway folder, builds it if the language builds
(15 s ceiling), runs it (5 s, stdin closed, 64 KB, killed as a tree on a timeout) and deletes the folder. Python and
JavaScript are run straight away; C is `engine.compile_c` (gcc, clang or Visual Studio); C++ and Rust use the engine's
`_COMPILERS` (C++ falls back to MSVC); TypeScript is `tsc --strict` then node; Kotlin is `kotlinc` then `java -cp`; Swift
is `swiftc` then the exe with the Swift runtime on PATH; Go, Zig and Odin are built (`go build`, `zig build-exe`, `odin
build`) and the exe run; Ruby, PHP and Lua are run by the engine's interpreter; SQL is a tiny driver script on `sqlite3`
that prints the rows of the LAST SELECT on one line (`a|b` per row, rows joined by `; `, NULL as NULL). Java (`java
Main.java`), C# (`dotnet run file.cs`), Dart (`dart run`) and Lisp (ABCL) compile inside the run command: those are
`Plan.one_step`, and the 5 s clock gets the 15 s build allowance on top (the test allows 9 s). **Environments**: the program
gets `child_env()` (SYSTEMROOT, TEMP, TMP only); the one-step tools and the interpreters that need to find their install
get a whitelist (`_TOOL_KEYS`: PATH, USERPROFILE, LOCALAPPDATA... never keys or tokens), with TEMP pointed into the folder
so what they leave is deleted with it; compilers get the machine's own environment (they need it). Compiler warnings are
never output; a failed build is `compile_error` with `snippet.rs:3:5: error...` (temp paths tidied) and its first error is
what a refusal quotes. **No toolchain => not offered**: `gotchas.available_languages()` is the registry languages whose
probe says yes AND that have at least one card; `/api/gotchas` and `/next` return them as `languages: [{id, name,
count, title}]` (display order); every route answers 400 "No Go toolchain is installed, so the Go quiz is not available on
this computer." (or "...has no cards yet.") for the rest, and the cards are still imported (`DECKS`), just not offered.

### Adding a deck (what a content author does)

Create `code_coach/gotchas/content_<id>.py` (or `content_<id>2.py`, `3`... for more) exposing `ITEMS`, written like the
existing ones (`q = make("<id>")`, then `q("slug", code, answer, [3 wrong], trap, why)`). **Touch nothing else**: the loader
finds the file by name, `__init__.py`, the registry and the tests need no edit. Cards are served in file order, so the first two
of a language's first module are what a new player meets first (`py-score-90`, `py-loop-var-list`, `c-int-division`,
`c-modulo-negative` stay first). Then run `pytest tests/test_gotchas_langs.py -k "<id>-deck"` (the test ids are `<id>-deck`,
so `-k rust-deck` runs just Rust; for the short ids use `-k "c-deck"` / `"go-deck"`): it checks the shape (unique ids with the
language's prefix, 16 lines and 76 columns at most, three distinct wrong options once whitespace is ignored, one-line
options, a trap of 100 characters at most and a 1-4 sentence why, no banned patterns from the registry, no
address-like answers) and then **runs every card for real** with the workbook's own runner (`engine.run_code`, a different code
path from the quiz's), and again with the quiz's runner (one build, two runs: same output, under 5 s). A module that fails
to import is skipped, recorded in `gotchas.LOAD_ERRORS` and fails `test_every_content_module_imports_cleanly` - it never takes
the app down. A language with no cards yet is skipped by the tests ("no <X> cards yet") and not offered; one whose toolchain
is not installed is skipped with the toolchain named. Python, JavaScript and C keep their own exhaustive oracles
(`test_gotchas_content.py`, and `test_gotchas_c.py` for the compilers/sanitizers); the generic file only samples them.
A language's `BANNED` list is the portability idea: make the answer the same on every machine and every run (no clock,
randomness, input, addresses, hash or map/set iteration order, unspecified evaluation order); when a card trips
one, change the card, never the list (unless the pattern is simply wrong).

### The cards

- **The oracle rule, strictly.** The answer written in `content_*.py` is never trusted: the tests run every card in the
  real toolchain and fail unless stdout is exactly the marked answer (Python: three hash seeds; the rest: the workbook runner
  once and the quiz runner twice from one build). **A new card**: `q("slug", code, answer, [3 wrong], trap, why)` - the code
  prints ONE line (`raises=True`, Python and JavaScript only, makes the answer an error name and the program must print
  nothing first); make the wrong options real misreads. Event-loop JS cards collect steps into an array and print once; keep JS
  environment-proof (no top-level `var`, no `window`). A program is at most 16 lines and 76 columns.
- **C**: the card is a whole program, compiled and run for real. `tests/test_gotchas_c.py` builds every card with this
  file's own subprocess calls (`-std=c11 -Wall -Wextra -pedantic`) as clang/gcc at -O0 with `-fsigned-char`, at -O2, at -O1 with
  `-funsigned-char`, under `-fsanitize=address,undefined`, and with Visual Studio at `/Od` and `/O2 /J`, and fails unless
  every build prints exactly the marked answer, the same bytes as the baseline, nothing on stderr; warnings must be in
  `BENIGN_WARNINGS` (never `NEVER_BENIGN`). Portable C only: no undefined behaviour, nothing implementation-defined (plain
  `char`, `sizeof(long)`, `%p`, `%.0f` half cases, argument evaluation order). About 2 minutes.
- **Seeds written while proving the runners** (3 each; extend them): TypeScript, C++, Java, C#, Go, Rust, Dart, Kotlin,
  Swift, Ruby, PHP, Lua, Zig, Odin, Lisp, SQL. Traps found on the way are in each `Lang.notes`: Lua `print(a, b)` is
  tab-separated; Zig prints to stderr; Swift `import Foundation` costs ~90 s the first time; TypeScript's lib is ES2020;
  Odin refuses an untyped 1e21; Go loop variables are per-iteration; Rust prints floats without exponents.
- **Serving** (`GotchaStore.pick`, in order): a card the user just added and not yet answered ("Yours"); the first two
  cards of a language's deck while fewer than two are seen; a card that is due (`ticks` counts
  answers per language; a miss is due 5-10 answers later, a miss you were Sure about 2-4 later and ahead of the
  rest, a right answer you only guessed 10-20 later: see "How sure, my reasoning, my traps"); an unseen card, at random; otherwise the card seen longest ago. `exclude` (the last 3 ids the client
  saw) is honoured unless it would leave nothing. `/api/gotchas/next` never carries the answer, the trap or the why;
  `POST /api/gotchas/answer {id, language, chosen, confidence?, note?}` returns them (`GET /api/gotchas/next?card=<id>` serves one
  named card the same way, answer hidden: that is My traps' Try again). Options are shuffled deterministically: a built-in card's
  right letter comes from a block-wise balanced shuffle (every four consecutive cards use A-D once) - the balance tests only
  look at decks of 40+ cards. Unknown id / language / chosen is 400.
- **Files** beside the progress file, written with Momentum's atomic writer and read with `momentum.engine.read_state`
  (a broken file is kept as `.bad`): `gotchas.json` (per-card `seen/right/last_day/last_tick/due`, per-language `ticks`,
  streak now/best, today's Daily 5, **all keyed by language id and created lazily**, so an old file keeps loading and a
  new language starts empty) and `gotchas_user.json`. Per card also `sure_right/sure_wrong/guess_right/guess_wrong`,
  `sure_run`, `due_kind`, `note` and `notes` (all optional on load: an old file without them is a card with no claims). Nothing goes into the progress file's schema.
- **Run it** is `POST /api/gotchas/run {id, language}`, not `/api/visualize`: the card's own program runs through
  `runner.py` (the same runner that checks a user's card). It takes a card id, never arbitrary code.
- **Daily 5**: five cards per language and calendar day (fewer if the deck is smaller), seeded by date+language, weighted
  missed 4 (any card still due, so a sure-and-wrong or shaky one counts as missed) / unseen 3 / right 1, made on the first request of the day and **kept in `gotchas.json`**. Any first answer to
  one of the five fills its dot; the answer that fills the last says `just_completed`.
- **Add a quiz I found** (`/api/gotchas/user`: GET list, POST create, POST `/preview`, DELETE `/{id}`; 400 on a refusal
  with the reason in words), for every language: the user pastes code (<= 60 lines), optionally types up to 4 options and
  picks the one they think is right. The server runs it **twice** and takes the real stdout as the truth; it refuses empty,
  too long, over 5 s, waiting for input (the language's `reads_input`), different output per run, nothing printed, a
  crash or non-zero exit (every language but Python and JavaScript, whose cards may be error cards), a syntax error, more
  than 10 lines / 300 chars of output - and a program that does not compile, quoting the compiler's first error. Typed options
  that match the real output are kept as the right one, the rest are misreads; blank slots are filled only by
  `generate_distractors`. Cards are served with a "Yours" badge, first right after adding, and can be deleted.
- **Momentum**: `gotcha` (12 XP, key `gotcha:<language>:<id>`, once a day per card, on each right answer only) and
  `gotcha_daily` (30 XP, key `daily:<language>:<date>`). The key is any string (`rules.clean_key`, 200 characters), so a
  new language needs nothing; `tests/test_gotchas_langs.py` pays one for a new language.

### How sure, my reasoning, my traps

Added 2026-10-21 to strengthen the think-hard-then-read-why loop. None of it touches Momentum (XP, keys and prices are unchanged).

- **How sure are you?** A two-way control above the answers, `Sure | Just guessing` (default Sure; clicks, or the keys **S** and **G**
  which *set* it, only before answering; kept for the session in component state, never saved). It is sent with the answer as
  `confidence: "sure" | "guess"`; the store cleans it (`clean_confidence`: anything else, any type, is "", never a 422) and counts it
  per card (`sure_right`, `sure_wrong`, `guess_right`, `guess_wrong`; `seen`/`right` keep counting every answer). After the reveal
  (`feedbackLine` in `lib/gotchas.ts`, the wording is held to no loss/shame words by a test): sure and wrong says "You were sure -
  this one is worth remembering"; right but guessed says "Right - but you guessed, so it will come back"; sure and right is the plain
  success; a wrong guess is the ordinary miss. The answer reply adds `confidence`, `comes_back` and `note`; `again_soon` is still
  just `not correct`.
- **Scheduling** (`store.RETURNS`, `return_offset`: the offset is inside the range, spread by a hash of card + answer count, so it
  is the same on every run): a **miss** (wrong, with a guess or no claim) is due **5-10** answers later; a **sure-and-wrong** miss
  **2-4** later (`due_kind` `sure_wrong`); a **right-but-guessed** card is "shaky" and comes back once **10-20** later (`shaky`).
  Among due cards the order is sure_wrong, then miss, then shaky, then the earlier due (`DUE_RANK`). A shaky card answered right
  and Sure (or right with no claim) is done like any right card; answered right with a guess again it is shaky again; answered wrong
  it is a miss. The browser withholds the last 3 cards it showed (`exclude`), so in the feed a +2 card shows from +3.
- **Mastered / "missed and not yet mastered"**: a card is in **My traps** when it was answered WRONG at least once (`seen - right
  >= 1`) and its last two answers have not both been right AND marked Sure (`sure_run < MASTERED_RUN = 2`; `sure_run` counts the
  current run of right-and-Sure answers, a guess, an unclaimed answer or a miss resets it). An old record has `sure_run` 0, so an old
  missed card shows until it is answered right-and-Sure twice. A card that was only ever right (even if guessed) is not a trap.
- **Your reasoning**: an "Add my reasoning" button under the answers (collapsed; one textarea, 300 characters with a counter,
  placeholder "Why do I think so? (optional)"), before answering only. Sent as `note` (trimmed, cut to 300 by `clean_note`); kept as
  the card's last `note` and a `notes` history of the last 3 `{day, note, correct}`. After the reveal the Why panel shows "What you
  thought:" with it. Never required, never changes scoring. **Keys**: `keyAction()` in `lib/gotchas.ts` is the one decision for
  every quiz key (1-4, A-D, S, G, Enter, Space, right arrow); it returns nothing while focus is in an INPUT, TEXTAREA, SELECT or
  contenteditable (the usual bug: typing a note answered a card), while My traps is open, or with Ctrl/Cmd/Alt. Escape inside the
  box closes the box only (stopPropagation); `tests/test_gotchas_ts.py` also checks the window handler delegates to it.
- **My traps** (`GotchaTraps.tsx`, an inline view that replaces the feed while open; the feed stays mounted, `hidden`, so an
  unfinished Add-a-quiz form survives): the header's "My traps" button, Escape or "Back to the quiz" returns (focus goes back to
  the button). Filter pills: the current language (default) | All languages. Each trap shows the code (compact `<pre>`, scrolls
  inside), language and card title (`card_title`: `py-score-90` is "Score 90", `mine-3` "Your card 3"), the trap line, the Why,
  "Missed N times", badges "Sure but wrong" (`sure_wrong > 0`, ever) and "Shaky" (the last answer was a right guess), "Yours", your
  last note, the last day, and **Try again**, which serves that card in the feed (a card of another language switches to it first).
  `GET /api/gotchas/traps?language=<id>|all` (default `all`; unknown language, or one with no toolchain, is 400; `all` is the offered
  languages) returns `{language, traps: [...]}` sorted by `store.sort_traps` (sure-but-wrong first, then most misses, then most
  recent day, then answer count; `sortTraps` in `lib/gotchas.ts` is the same rule and a test holds the two together). It only
  ever lists cards that have a record (already answered), never carries the answer key, includes your own cards on the same terms,
  and skips a record whose card no longer exists.

### Picking up where you left off

`web/src/lib/gotchaResume.ts` (2026-12-17; the user lost their place leaving the quiz to paste a line into Free mode):
one snapshot per language of the card on screen, the answer and its reveal (only once the reveal came back), the
reasoning being typed, Daily 5 mode and the last 10 cards shown. A module Map covers tab switches, localStorage
(`code-coach:gotchas-place:<language>`) a reload or a new window; 12 hours, then dropped. On return the card is
asked for again by id (a deleted card of your own falls back to a new deal); an answered one only refreshes the
counts. Nothing is paid or counted twice: answers are already on the server. Rules tested in node by
`tests/test_gotcha_resume.py`.

### The picker and the look

- **The picker** (`GotchaLangMenu.tsx`; the rules are pure functions in `lib/gotchas.ts`, tested in node): up to 4 quick
  buttons - the language on screen, then the last-used ones (`code-coach:gotchas-recent`), topped up with Python, JavaScript...
  - always shown in registry order so nothing jumps; plus **More** (an accent outline and the `on` class while its menu is
  open) listing every available language with its card count. The menu has a search box that filters as you type (names and
  ids that start with the text first, then ones that contain it), arrow keys / Home / End, Enter to pick, Escape to close
  (focus goes back to More) and closes on an outside click; `aria-activedescendant` keeps the focus in the search box. The
  choice is remembered in `code-coach:gotchas-language`; an id the server does not offer falls back to Python (the saved
  value is kept, so the language is back when its toolchain is). At 375 px the buttons wrap inside the pill and the menu is
  full width; the page never scrolls sideways.
- **Accent**: each card gets `--gq-accent` from `accentStyle(language)`: Python, JavaScript and C keep their old colours,
  every other language a hue from a salted hash of its id at fixed saturation and lightness (`ACCENT_S/L`), which
  `tests/test_gotchas_ts.py` holds to 4.5:1 on the card at EVERY hue, and to at least 5 degrees apart for the registry.
- **Colouring** (`lib/codeColors.ts`): `tokenize(code, syntax)`; every character ends up in exactly one run, so the runs
  join back into the source (tested for every card of every language, and for an odd string under every language's rules).
  Rust lifetimes and Lisp quotes are not strings (`charLiterals`), Lua's `--[[ ]]`, Lisp's `#| |#`, SQL's keywords in any case, Go's
  raw strings, `println!` macros and C-family `#directives` are handled by the data, not by name.
- **Look / accessibility**: the code is real text in a `<pre>`; token colours and card text are held to 4.5:1 by
  `tests/test_gotchas_ts.py`; right/wrong also carry a mark and screen-reader text; all motion is CSS and off under
  `prefers-reduced-motion`. At 375 px the page does not scroll sideways; only the code scrolls, inside the card.
- **Testing by hand**: use the sandbox copy (see Momentum), and note this machine's extra toolchains live in
  `~/toolchains` and the rust proxy in `~/.cargo`: with `USERPROFILE` redirected, make a junction
  (`New-Item -ItemType Junction -Path <temp home>\toolchains -Target C:\Users\Justin\toolchains`) and set `RUSTUP_HOME`
  and `CARGO_HOME` to the real ones, or those languages vanish from the menu (which is also the quickest way to check an
  unavailable language is hidden: delete the junction - only the junction - and restart the sandbox API). Drive it with synthetic
  `keydown` events on `document.body` for volume (the card carries `data-card-id`); `form_input` turns `[1, 2]` into
  `1,2`, so fill option fields through the native value setter instead. The hidden browser pane renders a beat late:
  read state with JavaScript rather than trusting the first screenshot.

### What card writers learned the hard way (per language)

Each deck was written against the real toolchain and the oracle caught these; they are not in `langs.py` notes.
- **Every language:** the harness `strip()`s output and compares the answer stripped, so an answer cannot start or end
  with spaces (start a padding card with a visible character such as `[` or `|`); wrong options are compared after
  collapsing whitespace, so options that differ only in spacing are rejected.
- **TypeScript:** library is ES2020 with no node typings; `NaN == NaN`, `+null` and `switch (2) { case 1: }` are
  `--strict` compile errors. **Java:** the launcher runs the first class in the file (helpers go nested or after `Main`);
  use `Locale.ROOT` in `String.format`. **Go:** `fmt` prints maps sorted (printing a whole map is safe); recent-Go
  features (`min`/`max`, `range N`, range-over-func) are fine on the registry's Go. **Rust:** avoid iterator-consumption
  cards on `zip` over ranges (std-specialised, version dependent).
- **C++:** clang errors on chained comparisons (`a > b > c`); `time` is banned even in a comment or string.
  **C#:** any compiler warning (nullable CS86xx, unused variable) lands in stdout and breaks the card, so cards build
  warning-free (`string?`); print doubles with `FormattableString.Invariant($"...")`; `cond ? 'a' : 0` types as `int`;
  two concurrent `dotnet run` builds can print an NU1900 warning (a flake, not a card problem). **Kotlin:** `List` is
  covariant, `listOf(a) + listOf(3)` appends an element when it type-checks. **Swift:** never import Foundation (a ~90 s
  first build); `Set`/`Dictionary`/`.keys`/`.values` and any `[digits : x]` pattern trip the ban; `lazy` collections can
  re-run closures on subscripting (use `first(where:)`); string ordering is by Unicode scalars.
- **Ruby 4.0:** `1e15.to_s` is `"1.0e+15"` (stay away from that boundary); `Hash#inspect` and `Set#inspect` changed in
  recent versions, so do not print them with `inspect`. **PHP 8.5:** warnings and deprecations print to **stdout** with the
  temp path, so a card that triggers one fails (`"a"++`, a multi-character string-offset write, `null` as an array offset,
  `${var}`, fractional float keys, `%` on floats, a bool-returning `usort` callback); skip version-dependent behaviour
  (`round()` changed in 8.4, `range("1","3")`, negative array keys); `echo` uses `precision=14`, `json_encode` the shortest
  round trip; no `mbstring`. **Lua 5.4 and 5.5** (a card must hold in both; this Linux machine has 5.5): 5.5 prints floats with every digit
  (`0.30000000000000004`, `9007199254740992.0`), so show a non-exact float with `string.format`; a `for` variable is
  constant in 5.5; `error(nil)` gives `<no error object>`; `#t` of a table with a nil inside is undefined (a card that
  relied on it printed 7 values in 5.4 and 2 in 5.5); a string operand in a bitwise op is an error; print a comparison instead of
  `inf`/`nan`; runtime errors carry the script path. **Dart:** `e.runtimeType` of a `TypeError` is the private
  `_TypeError` (use `e is TypeError`); `Future.catchError` throws if the handler's type does not match (use `.then<int>`).
- **Zig 0.16 and 0.17** (a card must hold in both; this Linux machine has 0.17): 0.17 removed array repeat `**`
  (write `var buf: [8]u8 = @splat(0);`), `errdefer |e|` captures and `std.meta.fields` (use `std.enums.values`).
  C#, Zig and Odin build inside the run command, so `engine._NO_ADDRESS_CAP` spares them the 700 MB cap.
- **Zig:** literal-only arithmetic is folded at compile time (overflow, division, `if` on constants become compile errors),
  so pass values through parameters or a mutated `var`; `{d:.N}` rounds the shortest decimal half up (pin it to a value
  like 0.16); `var x: T = undefined;` and the word `args` are banned; build a `const out = .{...}` to stay within 76
  columns. **Odin:** `[dynamic]int{1,2}` needs `#+feature dynamic-literals` (use `make` + `append`); do not print
  non-ASCII; `%5.2f` zero-pads; a whole-number float prints without `.0`; literal-bound `4..<0` and `~5` on an untyped
  constant are compile errors. **Lisp (ABCL):** `loop ... maximize` over nothing, fresh-binding-per-iteration closures and
  `sort` on a list are implementation-dependent; use `format t` (`print` emits a leading newline). **SQL (SQLite):**
  statements are split on `;` (none inside a string literal); `strftime` with fixed literals is the date route; always
  `ORDER BY` unless the result is one row.

## Momentum (one sense of progress across every mode)

A cross-app layer: XP, levels, a day streak with freezes, three daily quests and a
chest. It rewards and never punishes: no leaderboard, nothing online, no loss
wording ("you'll lose your streak" is out; a streak not yet added to today is shown
dimmed, not red). Server: `code_coach/momentum/` - `rules.py` is pure (the `XP`
price table, levels, combo, luck, `simulate()` for the streak, quests, chest),
`engine.py` is `Momentum` (the lock, `momentum.json` beside the progress file,
written whole then moved into place by `_write_json`, corrupt file kept as `.bad`). Routes:
`GET /api/momentum`, `POST /api/momentum/award {kind,key}` (unknown kind is 400,
a storage problem answers `{ok:false}` and never raises), `POST /api/momentum/chest`.

- **The client sends a kind and a key, never an amount.** Call `award("kind", key)`
  (`web/src/lib/momentum.ts`, fire and forget) exactly once at a mode's real success
  moment (a passing Check, a finished run), with the id of the thing done. The same
  kind and key pays once a day. Kinds are written as string literals: a test reads
  `web/src` and checks every one is in `rules.XP` and every `XP` kind is used (or
  listed, with a reason, in `rules.UNUSED_KINDS`). A new mode needs a kind in `XP`
  and one `award` call; do not award on a failure or on a page view.
- **Formulas**: level n begins at `50*n*(n-1)` XP; the combo is x1.0 +0.1 per award
  under 10 minutes after the last, max x2.0; about 1 award in 6 is lucky (x2..x5);
  the streak is consecutive days with a non-repeat award, today not yet counted does
  not break it, one missed day is bridged by a freeze (spent when you return), a
  freeze is earned at every 7th streak day (max 2) or from the chest, two missed days
  end it. Days are kept ~400; older ones fold into a `baseline` so the streak survives.
- **Screen**: `components/MomentumHud.tsx` (the strip in the mode bar and its popover;
  it is one button, flame + number only below 640px), `components/MomentumToasts.tsx`
  (mounted in `main.tsx`, bottom-centre, pointer-events none except the level-up card,
  CSS-only confetti), `lib/momentumView.ts` (the pure what-to-show logic, tested in
  node by `tests/test_momentum_view.py`). Brain Drills keeps its own stamps/streak.
- **Server-only kinds** (`rules.SERVER_XP`, empty at present): kinds the server would pay from
  what it sees itself (`Momentum.award_server`), refused by the award route (400). `LIFETIME_KINDS`
  (paid once ever, deduped by the file's `once` list) and `PASSIVE_KINDS` are kept for them. An
  award answer may carry a `label` that the toast says first. Quests can also read per-day
  counters (`DayStats.counters`) that are not awards. (The Farm mode used all of this; it was
  removed 2026-12-14 for the commercial edition.)
- **Testing by hand** writes to the real `momentum.json` like everything else: use the
  sandbox copy (API with `USERPROFILE`/`HOME` pointed at a temp folder, `VITE_API_PORT`
  and `VITE_UI_PORT` for the UI). In the dev UI the store is the module the app loaded,
  with its `?t=` suffix: import that exact URL to call `award` from the console.

## Checking the UI

Use the in-app browser at a desktop size (1400x900), and measure the DOM
with JavaScript rather than trusting screenshots: screenshots of the pane
time out or catch a canvas before it paints. Reset the viewport when done.

## Canvas's To-do track: a web page, checked in a browser

Built 2026-10-05. Twelve steps build a to-do list on a real page:
querySelector and textContent, classList, a click listener, an input's
value, createElement and append, trim, a form's submit with
preventDefault, remove(), event delegation, a counter, localStorage, and
an open step. The page grows as the steps do (a box at 4, a form at 7, ×
buttons at 8, a counter at 10), and each starter is still the step before.

```text
code_coach/canvas/
  content_dom.py   the steps: html (the page's <body>), css, starter, solution, check
  dom.py           builds the page (preview or check); headless Chrome for the tests
  dom_harness.js   loaded in the page's <head>: storage, cc.click/type/enter/reload
```

- **The check runs in a real browser, never a homemade DOM.** In the app,
  Check loads the page `POST /api/canvas/page` builds (mode `check`) in a
  hidden sandboxed frame. It posts `{type: "result"}` back, and a pass is
  counted with `POST /api/canvas/passed`. The server builds the preview's
  page too, so the preview and the check load the same document. Node
  never checks a page step (`/api/canvas/check` answers 400).
- A check's API is `cc.click(el, label)`, `cc.type`, `cc.enter` (Enter in a
  box, with the browser's implicit submission: it clicks the default
  button, else submits a one-field form), `cc.reload()`, `cc.logs()`,
  `cc.text`, plus `expect`, `$` and `$$`. Checks read the page, never the
  learner's variables.
- **Forms.** A sandbox without `allow-forms` never fires `submit` at all;
  the spec blocks it before the event. So:
  - the check frame has no `allow-forms`, and the harness fires `submit`
    itself, failing the check when nothing calls `preventDefault`;
  - the preview has `allow-forms`, and the harness's last-in-line window
    listener catches an unstopped submit; Code Coach reloads the preview
    and explains why.
- **localStorage.** The sandbox has none, so the harness puts an in-memory
  one on `window` (with property access, as the real one allows). The
  preview posts its contents up, and Run passes them back in, so Run is a
  reload. A check starts with it empty.
- **`cc.reload()`** fires `beforeunload`, `pagehide` and `unload`, then:
  - removes the window/document listeners and timers the code added;
  - puts the HTML back and runs the code again inside `{ }`, so its
    `const` and `let` don't clash with the first run's;
  - fires `DOMContentLoaded` and `load`.
- **Line numbers.** The code goes in as an injected script, so a stack
  reads `<anonymous>:line:col`. Take the line from the stack:
  `JSON.parse`'s error event reports the line of the JSON, not the caller.
- **Tests** (`tests/test_canvas_dom.py`) load every case in one headless
  Chrome (`dom.run_pages`, about 5 seconds), each in a frame sandboxed like
  the app's, and skip when there's no Chrome. The traps:
  - `--dump-dom` doesn't wait for out-of-process frames. Hence
    `--disable-features=IsolateSandboxedIframes`,
    `--disable-site-isolation-trials` and `--virtual-time-budget`, which
    make Chrome finish every frame's tasks first.
  - The host page must listen for messages from its `<head>`, or the
    first frames report before anyone hears.
- **Checking it by hand** in the in-app browser: its clicks and keys don't
  reach into a sandboxed frame. Drive the page from its own code instead,
  for example a draft that calls `requestSubmit()` once, guarded by a
  localStorage flag. When the pane isn't drawing, neither
  `requestAnimationFrame` nor ResizeObserver runs, so measure the DOM.

## Concepts (interview questions, one card at a time)

The tab predates this section; 2026-12-10 it grew from 528 to ~830 questions when the user asked for interview
questions to "brush up on" (a question, a button to see the answer, move on), general and language-specific, plus
each language's latest version, its history, and computer science culture.

```text
code_coach/concepts/__init__.py   Topic(id, name, blurb, order, questions, languages, group); topics(language);
                                  payload (each question carries `key`); GROUPS / group_of; question_key; all_keys
code_coach/concepts/bank.py..bank5.py   the older banks, imported by name
code_coach/concepts/bank_*.py     NEW banks, FOUND BY FILE NAME (a `TOPICS` tuple); LOAD_ERRORS held empty
                                  bank_general (Interview basics: JSON first), bank_memory, bank_versions,
                                  bank_history, bank_culture
                                  bank_foundations (2026-12-19: Git in practice, GitHub, bash, Linux,
                                  DNS, APIs and REST, RPC/gRPC/GraphQL; headings "Git & the command line" and
                                  "Networks & APIs", orders 1200-1260; quest `foundations`)
code_coach/concepts/store.py      concepts.json beside the progress file: {"seen"|"had"|"again": {key: day}}
web/src/components/Concepts.tsx, web/src/lib/concepts.ts (pure, tests/test_concepts_ui.py)
tests/test_concepts.py            the house rules for every question (asks end in ?, answers 121-699 chars of prose,
                                  no double spaces, nothing asked or answered twice, unique orders)
tests/test_concepts_progress.py   banks, headings, keys, the store, routes, quest ticks
```

- **Keys** are `topic:` + 8 hex of the question's words (`question_key`), so adding or reordering questions never moves
  a mark. Momentum's `concept` award uses the same key ("I had it" only).
- **Headings**: a topic's `group`, else a language topic is "Your language", orders 190-250 are "Web", the rest of the
  older bank "Systems". The "Your language" topics still follow the language picker (`languages`).
- **Cards**: a run is dealt (All / Not seen yet / Not yet, optional Shuffle) when the topic, filter or shuffle changes,
  never when a mark changes. Space shows the answer (and marks it seen), K = I had it, J = Not yet, right arrow /
  Enter = next, left = back (`cardKey`). The List view keeps the old show-all behaviour. View kept in
  `code-coach:concepts-view`.
- **bank_versions.py is dated** ("Latest Versions (December 2026)", every answer "as of December 2026", checked
  against the projects' own announcements). Refresh it yearly; Python ships each October, ECMAScript each June, Rust
  every six weeks, Java each March and September.
- **A new heading** goes in BOTH `concepts.GROUPS` and `GROUP_ORDER` in `web/src/lib/concepts.ts`, in the same order
  (a test compares them; before 2026-12-19 a missed one just sorted last unnoticed).
- **Adding a topic**: a new `bank_<theme>.py` with `TOPICS = (Topic(..., group="..."),)`, an `order` no other topic
  uses, then `pytest tests/test_concepts.py tests/test_concepts_progress.py`.

## Quests (the first tab: "Quests", mode id still `session`)

Built 2026-12-06. The user never got on with the Session queue and pictured "the game Legend of Zelda when you're
looking through the quests": goals made of PARTS of the existing material ("a beginner might have the first 25
exercises in the workbook and the first 5 sets of brain drills"). Nothing new is written for a quest; it is a route.

```text
code_coach/quests/__init__.py   Objective(kind, id, language) / Chapter / Quest; writers wb("python", "1-25" or ids),
                                brain(language, *ids), of(kind, *ids), chapter(name, blurb, *parts); log(progress)
code_coach/quests/quest_*.py    one QUEST per file (+ ORDER, lower first), FOUND BY FILE NAME; LOAD_ERRORS held empty
web/src/components/QuestLog.tsx, web/src/lib/quests.ts (pure, tests/test_quests_ui.py), web/src/styles/quests.css
tests/test_quests.py            every objective exists in its mode (and language); done marks come from each mode
```

- **Kinds**: `workbook`, `brain` and `concepts` carry a language (a shared Concepts topic is sent with language ""
  so Go never switches the app for it; done when every question in the topic was revealed); `weblab`; and every Session source key (forms, predict,
  styles, drills, magnets, errors, trace, bughunt, regex, puzzles, cases, flutter, tickets). `MODES` maps a kind to its
  tab (a test holds every tab to `ModeBar.tsx`).
- **Three checks, READ, never stored** (2026-12-16/17, the user's design; an objective is done with all three):
  a Workbook page earns one per third of its exercises solved, rounded up (20: at 7, 14, 20); a Concepts topic one
  per third of its questions revealed; a Web Lab flag all three; a session kind one per pass (its count). A Brain
  Drills activity (`brain_checks`): one per GOOD round in that language - no misses, or misses fixed: every result
  carries a `round` id and the browser posts `POST /api/brain/cleared {round}` when a retry ends with nothing missed,
  which stamps `cleared` on that result - and the THIRD check also needs one round with no misses on the first try
  ("you're allowed to have misses, but you have to have gone back and fixed them"; rounds saved before the ids have
  none and stay unfixed). "Next" is the first objective with no check.
- **The tab** (2026-12-17): the mode bar says "Quests"; the screen has ONE heading, "Quests", with a History toggle
  button on the same line (blue while on) that swaps the quest log for `QuestHistory.tsx` (`/api/quests/history`:
  only what you have played, grouped like the log, with checks, last day and Go; anything in no quest under
  "Elsewhere"). The Session queue is HIDDEN, not deleted (no button leads to it; the user stopped using it, and it would
  need reworking to come back). 46 quests: the original 8, 15 languages, 11 tracks (ML uses Workbook 372-381;
  company-inspired tracks have descriptive names, e.g. "Aerospace and flight software") and, 2026-12-17, six built from
  material no quest used (Debugging by eye, Logic and flow, Objects and identity, JavaScript under the hood, Python deep
  dive, Strings and text), then five more the same day (JavaScript projects: training, music and cooking; Regular
  expressions from zero; The ticket queue; When game code breaks; Second looks), after which every Workbook page and
  every Brain Drills activity is in a quest (Forms, part of Predict and Bug Hunt are not). `wb()` takes a range
  "57-80" or one page number "69". A test that needs something in no quest takes it out of `quests()` itself
  (`mock.patch.object`): there are no leftovers to rely on.
- **Check marks to chase** (2026-12-23; the user: "dangling the carrot in front of you"): grey until earned, then
  blue. The Workbook's row has one after exercises 7, 14 and 20 (`Goal` in `Workbook.tsx`; it counts how many are
  solved, in any order, and stamps only when earned while you watch); `ChaseMarks.tsx` has the rest: `ChaseMarks` (page
  list, Concepts), `ItemChase` (each quiz tab's title: a check per pass), `QuestChase` (Brain Drills cards and finish
  screens, read from the quest log through `useChecks`). An item in NO quest (most Forms, over half of Predict and
  Magnets) is announced by `ItemChase` through `noticeOutsideQuests`, so a mark never turns blue without the pop-up; one
  in a quest is left to `questWatch`, so there is never a second. A new quiz tab: `ItemChase` in its `<h3>`.
- **Check notices** (2026-12-19; the user: "anywhere it earns you a check mark ... an indication that you got your
  check mark"): `QuestToasts.tsx` (mounted in `main.tsx` beside MomentumToasts; top centre since 2026-12-23, so the two never overlap)
  shows "Check 2 of 3 earned / Printing · Workbook · Python / Python from zero - 14 of 20 solved, next check at 20".
  `lib/questWatch.ts` reads `/api/quests` once at start, and again 700 ms after each `pulse()` (several pulses read
  once); the pure `checksEarned(before, after)` in `lib/quests.ts` (tests/test_quests_ui.py) names every objective whose
  checks went up (one notice per kind:language:id, even when two quests share it; an objective new since the last
  reading earns nothing). `award()` pulses after every success, so every mode that earns XP is covered with no edit; the
  two quest steps that pay none pulse in `api.ts` (`markConcept`, `clearBrainRound`). A NEW way to earn a check that
  calls neither must call `pulse()`. The Workbook also shows the page's three marks beside "7 / 20" (hover: next at N).
- **Go** (`lastKeys.aimQuest`): session kinds go through `aimAt` (the "last" keys); workbook / brain / weblab write a
  ONE-SHOT aim (`QUEST_AIM_KEYS`, read and removed by `takeAim` in `Workbook.tsx`, `BrainDrills.tsx` - starts the
  activity ahead of a saved round - and `WebLab.tsx`). An objective in another language switches the app first
  (`App.switchLanguage` waits for the session reload, so the mode mounts in the new language) and the button says so.
- Names are content and cached (`functools.cache`); `_workbook_pages` reads `workbook.pages()`, never the payload
  (which runs every reference program: 17 s). The first `log()` pays the Brain Drills import (~3 s), then ~0 s.
- **Easiest first** (2026-12-23, the user on the bug bounty quest): a chapter opens with Workbook and Brain Drills, the
  other quizzes follow, and the Web Lab comes last; it, HTML and CSS stay out of the opening chapter
  (`test_the_bug_bounty_quest_starts_easy_and_keeps_the_web_lab_for_last`).
- **Adding a quest**: a new `quest_<id>.py` with `QUEST = Quest(...)` and `ORDER`; run `pytest tests/test_quests.py`.

## Break it (find the input that breaks a promise)

Built 2026-12-23, the first of the game-like modes the user picked. Mode id `breakit`, tab "Break it" before Bug Hunt.
You get a function and what it promises, call it for real, and find each `Crack` (a way to break it), then a smaller
input for it. Bug Hunt starts from a report; here nobody has told you anything is wrong.

```text
code_coach/breakit/__init__.py    Round / Crack, KIT (the ideas collected), input rules, `size`, rounds()
code_coach/breakit/content_*.py   ROUNDS, FOUND BY FILE NAME: content_py (13), content_js (10; TypeScript plays these)
code_coach/breakit/run.py         one run of the code on typed inputs, compared with the round's Python `solve`
code_coach/breakit/store.py       breakit.json beside the progress file; payloads that give an open crack nothing away
web/src/components/BreakIt.tsx, web/src/lib/breakit.ts (pure, tests/test_breakit_ui.py), web/src/styles/breakit.css
tests/test_breakit.py             every round searched exhaustively over a small alphabet
```

- **A break must be fair**: an input outside the promise (`types`, `allows`) is refused, never a break and never a try.
  So the promise text has to cover every crack, e.g. say what an empty list gives.
- **Size** is the input's characters as compact JSON. `Crack.smallest` is claimed to be the smallest there is, and the
  test runs every shorter input to prove it. `when(*args)` is only asked about an input that DID break the round; the
  test also fails if any break belongs to no crack. `keeps=True` makes changing the caller's list a break;
  `hangs=True` is a crack that never finishes; `sealed=True` hides the code until the first break.
- **Adding a round**: a `Round` in a `content_*.py`, answers worked out by hand in the test's `BY_HAND`, and an
  `ALPHABET` entry if it takes text. Momentum `breakit` (12 XP) pays per crack, first time only, never for a shown one.
- Not in Quests yet.

## Fill the gap (the step between Magnets and the Workbook's empty box)

Built 2026-12-24; the user picked it from a list of drills. Mode id `fillgap`, tab before Workbook. A Workbook program with
pieces missing: "One gap", "A few gaps", "Mostly gaps" (each another exercise of the page), then the Workbook's empty box
on the same page. Three steps passed = the page's three check marks.

```text
code_coach/fillgap/__init__.py    which pieces go: tokens, scoring, rounds(language), pool, gaps, fill
code_coach/fillgap/store.py       fillgap.json beside the progress file; a Round's payload, hints and check
web/src/components/FillGap.tsx, web/src/lib/fillgap.ts (pure, tests/test_fillgap_ui.py), web/src/styles/fillgap.css
tests/test_fillgap.py             every round of every language; played for real in the interpreted ones
```

- **There is no content.** Everything is computed from the Workbook's reference answers, so a new Workbook page or language
  is here at once. What a page teaches goes first: pieces its exercises share and other pages rarely use. Brackets and
  commas, imports and a language's fixed lines (Zig's setup, Java's class) are never taken out.
- **A gap has to be workable-out**: a name used twice keeps its first mention; a number or text goes only when the
  sentence says it or every exercise has it.
- **Any piece that works is right**: the check runs the program (`workbook.judge`, shared with the Workbook's check).
  Showing a piece means that round passes nothing. `IDLE` lists pieces that make no difference to the output;
  `test_the_one_gap_always_matters` types nonsense into every page's first gap and names any page to add there.
- Momentum `fillgap` (12 XP) per step, first time only. Not in Quests yet.

## Your game (pick a starter, then mod it)

Built 2026-12-23, the second game-like mode the user picked ("you start with your starter game"). Mode id `yourgame`, tab
before Canvas. You pick one of three small JavaScript games and keep it: each card is a change to write yourself,
anywhere in the code, and a check plays the game to see if it is true yet. Original games and names only.

```text
code_coach/yourgame/__init__.py    Starter / Mod / Edit (after, before, instead of one whole line), STAGES, checks
code_coach/yourgame/content_*.py   one Starter each, FOUND BY FILE NAME: dodge, drift, leap (10 mods each)
code_coach/yourgame/store.py       yourgame.json beside the progress file: code, a hand of 3 cards, up to 40 versions
web/src/components/YourGame.tsx, web/src/lib/yourgame.ts (pure, tests/test_yourgame_ui.py), web/src/styles/yourgame.css
web/src/lib/gamePage.ts            the live preview's page, shared with CanvasMode.tsx
tests/test_yourgame.py             cards added in many orders, other ways, mistakes, the store, the routes
```

- **Cards come in any order**, so a check may rely only on what its card says and on the starter's own `names` (and on
  `needs`). The tests add each card's `edits` in many orders: the check must fail before and pass after.
- **Checks play, they do not read code.** A new mod needs its `edits` (one way, shown on request), another way that passes
  and a mistake that fails with useful words.
- Routes: `GET /api/yourgame`, `POST /api/yourgame/{action}`. Momentum `yourgame_mod` (30 XP) for a finished card, not
  for one whose answer was shown. Every finished card keeps a version, so a broken game can go back.
- Not in Quests yet.

## Web Lab (bug bounty warm-up)

Built 2026-12-06 after the user's plan to train for Hacker101 / HackerOne (web: HTTP, reading JavaScript, SQL basics,
Python for scripts). The user said it must NOT replace Hacker101's free material: it is a warm-up that points there
when it feels easy (the tab says so). Mode id `weblab`, tab "Web Lab" after Case files.

```text
code_coach/weblab/
  site.py        Bramble Books: a DELIBERATELY vulnerable shop on http.server; each bug is marked "THE BUG (<id>)"
  challenges.py  CHALLENGES (21, easiest first): brief, start path, 3 hints, why / fix / h1 (shown once solved); SKILLS
  flags.py       flag = "FLAG{" + HMAC-SHA256(secret, id)[:16] + "}"; proof_nonce for the XSS alert hook
  __init__.py    weblab.json beside the progress file (secret, solved {id: day}, hints {id: n}, pid); overview,
                 reveal_hint, submit_flag (names the challenge a wrong-but-real flag belongs to); ensure_running
web/src/components/WebLab.tsx, web/src/lib/weblab.ts, web/src/styles/weblab.css
tests/test_weblab.py      every challenge EXPLOITED over real HTTP against the site in a thread (the hint-3 payload)
tests/test_weblab_ui.py   lib/weblab.ts in node
```

- **Safety by construction**: `serve` refuses any host but loopback; the lab is its OWN process and port (8780,
  `CODE_COACH_WEBLAB_PORT`), so it is a different origin from Code Coach and injected script cannot touch the app;
  SQLite `:memory:` rebuilt by `Lab.reset` (`POST /reset` on the lab, the tab's "Reset the shop"); downloads read a
  dict (`_vfs`), never the disk. `ensure_running` (route `POST /api/weblab/start`) starts `python -m
  code_coach.weblab.site` detached with `WEBLAB_SECRET`/`WEBLAB_PORT` in a bare environment; "ours" = the lab's
  `/__proof` answers 404 to OUR nonce (403 means another secret: that pid is killed and ours started).
  `tools/launch/stop.ps1` stops 8780 too.
- **XSS is judged on the server**: every lab page wraps `alert()` so a real alert fetches
  `/__proof?n=<nonce>&page=<location>`; the server pays `xss-reflected` only if that page's `q` holds a tag, and
  `xss-stored` only if that book's stored reviews hold an event attribute or a script tag. alert() from the
  console on a clean page earns nothing.
- **Adding a challenge**: a bug in `site.py` (mark it `THE BUG (<id>)`), a `Challenge` in `challenges.py` (keep
  levels ascending), and an exploit test named `test_<id with _>` in `ExploitTests` (a test requires one per id).
  Momentum `weblab` (40 XP) on the first capture only.
- The in-app browser pane refuses to open lab URLs that carry an XSS payload; check those with the tests or curl.
- **The second set** (2026-12-18, the user asked for more modules to go from practice to professional, with nothing
  that infringes copyright: every brief, hint and note is written for this app). `verbose-error` (debug traceback on
  `/api/books/<word>`), `mass-assignment` (`/account/profile` copies every posted field, `role` included),
  `pin-brute` (3-digit `/staff/door`, new random PIN per reset, no lockout; the test tries all 1000), `coupon-stack`
  (used-once check is case-sensitive, validity check is not), `ssrf` (`/api/preview` is a PRETEND fetcher,
  `_fake_fetch`: it never opens a socket; it knows `bramble.local` and a fake metadata tree at 169.254.169.254, blocks
  only localhost names, and answers 502 for every other host), `jwt-none` (`/account/api` token, `/api/me` accepts
  `alg: none`), `reset-host` (`/forgot` builds the link from Host / X-Forwarded-Host and "the victim clicks" a link to a
  foreign host; the flag only for username admin). New SKILLS headings: auth, logic, server. The quest's last chapter
  "Going pro" routes them with the Concepts heading **Security** (`concepts/bank_bugbounty.py`: bb-rules,
  bb-reports, bb-method, bb-linux; orders 1100-1130; "Security" added to `GROUPS` and to `GROUP_ORDER` in
  `web/src/lib/concepts.ts`).

## React (2026-12-17: "the full suite of tools, like TypeScript or Flutter")

React is JavaScript with JSX, so it lives inside the JavaScript app language. Nothing installs: React 19 and esbuild
come from `web/node_modules`, and every React program runs in headless Chrome (`code_coach.canvas.dom.run_pages`).

- **The runner** (`code_coach/react/runner.py`; `missing()` names what is absent, `engine.if_react(items)` drops React
  content when it is): code is bundled as an IIFE (`--jsx=automatic`, development React) and mounted with `act`.
  `run_program(code, probe=...)` is "what does it print": the console.log lines, or the page's innerHTML when nothing
  logged. `engine.run_code(language="react")` (and JavaScript with `export default`) goes there. Errors are named by
  App line through the bundle's source map (`_decode`, `_where`). `run_hunt` mounts one component per Bug Hunt case
  (props from the case, `changed` = props mutated).
- **Where React shows up**: the React tab (`react/content.py`, 38 questions, `ReactMode.tsx` = FlutterMode with a
  `setup`); Workbook JavaScript pages 268-277 (`content_jsreact.py`, `emit_jsreact.py`); Predict (`predict_react.py`),
  Errors, Magnets (13), Bug Hunt (7, family "React"), Gotchas ("React Quiz", `rx-` cards, a `Lang` after TypeScript);
  Slides (3 decks, ORDER 90-92, run by `tests/react_oracle.py` from `slide_runners.py`); Concepts (`bank_react.py`:
  React and React Native); Brain Drills JavaScript (`pack_reactcore.py`: What Shows, Log Order, Render Again?, Will It
  Render?; ids `rx_*`, `oracle="react"`, "Run it" posts language `react` to `/api/brain/run`); the React quest; and
  the Canvas **React track** (below).
- **Explain my code for React** (`code_coach/explain_jsx.py`, 2026-12-17; `/api/explain` sends JavaScript or TypeScript
  that `_is_react_code` to it). Line by line like `explain_js` (which it falls back to for plain JavaScript lines):
  imports, components, every hook (an effect's list is read from the line that CLOSES it), setters and dispatch,
  `ref.current`, JSX elements and attributes (a multi-line tag is tracked; `onClick={hello()}` is called out: it runs
  while drawing), components and props, fragments, text, `{list.map}`, `{a && b}` (the 0 warning only when the left
  side counts something), `{a ? b : c}`, nested tags. The sentences about React's behaviour are `FACTS`, each said once
  per explanation, and `tests/test_explain_jsx.py` runs a program per fact in real React (a fact with no check fails).
  Coverage: every line of every piece of React code in the app (`tests/jsx_corpus.py`) gets a specific row. The
  output note is a real run (`NOTE_PROBE`: what it logged and what is on the page).
- **Canvas React track** (`canvas/content_react.py`, 12 steps, a shopping list: JSX, props, lists and keys, state, a
  controlled input, add, update, remove, derived values, an effect + localStorage, undo, a sorted view). Steps have
  `surface="react"` and reuse the To-do page machinery: `dom.page` bundles App.jsx (`react/canvas.py`, cached) and
  mounts `default` on `#root`; in a check, `cc.click/type/enter` go through React's `act` (`window.__ccAct`), and the
  harness maps bundle line:col to App.jsx lines (`data.lines`). A build error is "Your code has a mistake on line N".
  The editor tab says App.jsx. A focus step was dropped: the check frame is hidden, so nothing in it can take focus.
  Tests: `tests/test_canvas_react.py` (solutions, starters, MISTAKES, OTHER_WAYS, line numbers; one Chrome, ~20 s).
- **Facts the oracle taught**: useReducer dispatching the same state still calls the component again (useState with
  the same value bails out early); StrictMode doubles effects only at the root; a prompt with `${` trips the JS brain
  shape rule.

## Bash (2026-12-24: scripts that run walled off)

The user agreed Bash was the one language missing. It is the language whose beginner mistakes delete files, so unlike
every other language it never runs with the server's own privileges.

- **The wall** (`code_coach/bashbox/__init__.py`): `engine._interpreter_for(".sh")` returns a bubblewrap command (`bwrap
  --unshare-all`, `/usr` read-only, a home in memory, no `/etc`, no network, output capped at 200 KB, 128 processes) or
  nothing. Where bwrap is missing or not allowed, Bash is NOT run: exit 127 and `missing()` says why. **Never add a
  fallback that runs bash directly**, and never `--bind` anything (`NoBoxTests`, `WallTests` in `tests/test_bash.py`; probe
  the wall with reads and `touch`, never with a destructive command). A run takes about 10 ms.
- **The practice folder** (`code_coach/bashbox/practice/`, 13 small files) is copied in fresh for every run, like SQL's
  sample tables. The Workbook shows it ("Your practice folder", from `files` in `/api/workbook`). Changing a file changes
  the expected answers, which are worked out from it.
- **The Workbook book**: 25 pages of 20 numbered 1-25 on their own (8 beginner, 9 intermediate, 8 advanced):
  `content_bash.py` (1-13), `content_bash2.py` (14-25), `emit_bash.py` (one shape per page). A row is (prompt, script,
  expected), and expected is Python over the practice files. Bash shares no page with the other languages, so like SQL it
  is not in `emit.LANGUAGES`. A check accepts exit status 1 with the right output (a last `[[ ]] &&` that was false).
- **Gotchas**: `content_bash.py`, 50 `sh-` cards; **Typing**: theme `bashcode` (`typing/bash_lines.py`); **Quest**: `bash`,
  which takes in the whole book. Not built: Brain Drills, Explain my code, Predict, Magnets, Slides, a glossary.
- `.wb-example` and `.wb-wanted code` are `pre-wrap`: spaces can be the answer.

## Ideas not built yet

- Node practice (files, arguments, a small server).
- A build-from-blank project: spec and tests, no starter.
