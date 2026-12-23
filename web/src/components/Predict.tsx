/**
 * Predict the output: read the code, say what it prints.
 *
 * The Forms screen asks you to write a function. This asks the other
 * question, and it is the one that finds out whether you know what the
 * language does rather than what you meant it to do.
 *
 * The whole design turns on one thing: you commit before you find out. The
 * answer is not in the payload, the Run button is not on screen, and the
 * only way to see what the snippet prints is to say what you think it prints
 * first. A guess you can check cheaply is not a guess.
 *
 * Then, if you were wrong, Watch it run steps through the same snippet and
 * shows the shared list, the loop variable that outlived its loop, the
 * generator that was already empty. Being wrong and then watching it happen
 * is the point of the mode, and it is the part neither Codewars nor
 * freeCodeCamp can do because neither has a tracer.
 *
 * The explanation arrives either way. Being told only that you were wrong
 * teaches you that you were wrong.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { checkPredict, fetchPredicts } from "../api";
import { award } from "../lib/momentum";
import { ItemChase } from "./ChaseMarks";
import { VizPanel } from "./VizPanel";
import type { PredictCheck, PredictList, PredictPuzzle } from "../types";
import { LAST_KEYS } from "../lastKeys";
import { languageName, languageTag } from "../lib/languageNames";
import NextButton from "./NextButton";

/** What you guessed, per puzzle, so coming back does not lose it. */
const DRAFT_KEY = "code-coach:predict-drafts";

/** Which puzzle you were on. */
const LAST_KEY = LAST_KEYS.predict;

function readDrafts(): Record<string, string> {
  try {
    const raw = localStorage.getItem(DRAFT_KEY);
    return raw ? (JSON.parse(raw) as Record<string, string>) : {};
  } catch {
    return {};
  }
}

function writeDrafts(drafts: Record<string, string>): void {
  try {
    localStorage.setItem(DRAFT_KEY, JSON.stringify(drafts));
  } catch {
    /* a blocked store is not worth interrupting practice for */
  }
}

/**
 * Which to offer next: fewest goes, and of those the longest ago.
 *
 * The count alone cannot separate two things done twice, and the one
 * from last week is worth more than the one from this morning. Never
 * done sorts first because its date is empty, which is before every
 * real one.
 */
function nextUp<T extends { done: number; last: string }>(
  all: T[],
): T | null {
  if (!all.length) return null;
  return all.reduce((best, item) => {
    if (item.done !== best.done) return item.done < best.done ? item : best;
    return item.last < best.last ? item : best;
  }, all[0]);
}

/** Only the language picked in the top bar, with no headings left empty by that. */
function inLanguage(list: PredictList | null, language: string): PredictList | null {
  return list ? { ...list, families: list.families.filter((f) => f.language === language) } : null;
}

/**
 * Only the language picked in the top bar, like Bug Hunt and Magnets: every
 * language mixed in one list is several languages' worth of list for someone
 * learning one, and the picker is where the language is chosen for every screen.
 */
export default function Predict({ language: picked }: { language: string }) {
  const [allLanguages, setList] = useState<PredictList | null>(null);
  const list = useMemo(() => inLanguage(allLanguages, picked), [allLanguages, picked]);
  const languageRef = useRef(picked);
  languageRef.current = picked;
  const [chosen, setChosen] = useState("");
  const [guess, setGuess] = useState("");
  const [result, setResult] = useState<PredictCheck | null>(null);
  const [checking, setChecking] = useState(false);
  const [watching, setWatching] = useState(false);
  const [error, setError] = useState("");
  const drafts = useRef<Record<string, string>>(readDrafts());

  useEffect(() => {
    let alive = true;
    fetchPredicts()
      .then((data) => {
        if (!alive) return;
        setList(data);
        const all = (inLanguage(data, languageRef.current)?.families ?? []).flatMap((f) => f.puzzles);
        let last = "";
        try {
          last = localStorage.getItem(LAST_KEY) ?? "";
        } catch {
          last = "";
        }
        const start = all.find((p) => p.id === last) ?? all[0];
        if (start) setChosen(start.id);
      })
      .catch((e: unknown) => {
        if (alive) setError(e instanceof Error ? e.message : String(e));
      });
    return () => {
      alive = false;
    };
  }, []);

  const puzzle: PredictPuzzle | null = useMemo(() => {
    if (!list) return null;
    for (const family of list.families) {
      const found = family.puzzles.find((p) => p.id === chosen);
      if (found) return found;
    }
    return null;
  }, [list, chosen]);

  // Keyed on which puzzle, not on the object: recording a correct
  // answer rebuilds the list, and an effect watching the object would
  // fire and clear the verdict that had just appeared.
  useEffect(() => {
    if (!chosen) return;
    setGuess(drafts.current[chosen] ?? "");
    setResult(null);
    setWatching(false);
    try {
      localStorage.setItem(LAST_KEY, chosen);
    } catch {
      /* not worth interrupting practice for */
    }
  }, [chosen]);

  const onGuess = useCallback(
    (next: string) => {
      setGuess(next);
      if (puzzle) {
        drafts.current = { ...drafts.current, [puzzle.id]: next };
        writeDrafts(drafts.current);
      }
    },
    [puzzle],
  );

  const check = useCallback(async () => {
    if (!puzzle || checking) return;
    setChecking(true);
    setError("");
    try {
      const got = await checkPredict({ puzzle_id: puzzle.id, guess });
      setResult(got);
      if (got.passed) {
        award("predict", puzzle.id);
        setList((was) =>
          was
            ? {
                families: was.families.map((f) => ({
                  ...f,
                  puzzles: f.puzzles.map((p) =>
                    p.id === puzzle.id
                      ? {
                          ...p,
                          done: got.done,
                          last: new Date().toISOString(),
                        }
                      : p,
                  ),
                })),
              }
            : was,
        );
      }
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setChecking(false);
    }
  }, [puzzle, guess, checking]);

  const leastDone = useMemo(
    () => nextUp(list?.families.flatMap((f) => f.puzzles) ?? []),
    [list],
  );

  /** Which language the open puzzle is in, for the tracer and the label. */
  const language = useMemo(() => {
    const family = list?.families.find((f) =>
      f.puzzles.some((p) => p.id === chosen),
    );
    return family?.language ?? "python";
  }, [list, chosen]);

  /* Switching language with one open: it is no longer on the list, so move
     to the first of this language's. */
  useEffect(() => {
    if (!list) return;
    const here = list.families.flatMap((f) => f.puzzles);
    if (here.length && !here.some((x) => x.id === chosen)) setChosen(here[0].id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [picked, allLanguages]);

  if (error && !list) {
    return <div className="lessons-empty">Could not load these: {error}</div>;
  }
  if (!list || !allLanguages) return <div className="lessons-empty">Loading…</div>;
  if (!list.families.length) {
    /* Say which languages do have them rather than show an empty screen that
       looks broken. Taken from the list, so it cannot fall out of step. */
    const have = [...new Set(allLanguages.families.map((f) => f.language))]
      .map((l) => languageName(l))
      .join(", ");
    return (
      <div className="lessons-empty" data-testid="puzzles-none">
        None of these in this language yet. There are puzzles in {have} — switch
        the language at the top to try them.
      </div>
    );
  }
  if (!list || !puzzle) return <div className="lessons-empty">Loading…</div>;

  return (
    <div className="lessons-wrap">
      <nav className="lessons-list">
        <h2>Predict</h2>
        <p className="lessons-intro">
          Read it, say what it prints, then find out. Every one of these is
          correct code - Python, JavaScript or Dart - that does something
          most people get wrong first time.
        </p>
        {leastDone && leastDone.id !== chosen ? (
          <button
            type="button"
            className="ws-btn kata-next"
            onClick={() => setChosen(leastDone.id)}
            title={
              leastDone.done
                ? `${leastDone.name} — right ${leastDone.done} so far, and `
                  + `the longest ago of those`
                : `${leastDone.name} — not tried yet`
            }
          >
            Next up: {leastDone.name}
          </button>
        ) : null}
        {list.families.map((family) => (
          <div key={family.name} className="wb-section">
            <h4 className="wb-section-head">
              {family.name}
              <span className="wb-section-count">
                {languageTag(family.language)} ·{" "}
                {family.puzzles.length}
              </span>
            </h4>
            {family.puzzles.map((p) => (
              <button
                key={p.id}
                type="button"
                className={`lessons-pick${p.id === chosen ? " on" : ""}`}
                onClick={() => setChosen(p.id)}
              >
                <span className="lessons-pick-name">{p.name}</span>
                {p.done ? (
                  <span className="lessons-pick-blurb">
                    right {p.done}&#215;
                  </span>
                ) : null}
              </button>
            ))}
          </div>
        ))}
      </nav>

      <article className="lessons-open wb">
        <header>
          <h3>
            {puzzle.name}
            <span className="predict-lang">
              {languageName(language)}
            </span>
            <ItemChase kind="predict" id={puzzle.id} name={puzzle.name} where="Predict" checks={puzzle.done} />
          </h3>
        </header>

        {/* Read-only on purpose. Editing it would answer the question. */}
        <pre className="predict-code">{puzzle.code}</pre>

        <p className="wb-prompt">What does this print?</p>
        <textarea
          className={
            "wb-code" + (result ? (result.passed ? " ok" : " bad") : "")
          }
          value={guess}
          spellCheck={false}
          autoCapitalize="off"
          autoCorrect="off"
          aria-label="What you think it prints"
          placeholder={
            picked === "sql"
              ? "The rows, one per line, values separated by spaces (the header is optional; (no rows) or blank for none)…"
              : "One line per line of output…"
          }
          onChange={(e) => {
            onGuess(e.target.value);
            // A verdict next to a changed guess says something untrue.
            if (result && !result.passed) setResult(null);
          }}
          onKeyDown={(e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
              e.preventDefault();
              void check();
            }
          }}
        />

        <div className="wb-actions">
          <button
            type="button"
            className={`ws-btn primary${result ? " on" : ""}`}
            onClick={() => (result ? setResult(null) : void check())}
            disabled={checking || !guess.trim()}
            aria-pressed={!!result}
            title={result ? "Click again to hide the result" : undefined}
          >
            {checking ? "Checking…" : "Check"}
          </button>
          <span className="wb-chord">Ctrl+Enter</span>
          <button
            type="button"
            className={watching ? "ws-btn on" : "ws-btn"}
            onClick={() => setWatching((open) => !open)}
            // Only after answering. Stepping through it first is reading
            // the answer, which is the one thing this mode is not for.
            disabled={!result}
            title={
              result
                ? "Step through it and watch it happen"
                : "Say what you think it prints first"
            }
          >
            {watching ? "Hide run" : "Watch it run"}
          </button>
          <NextButton
            items={list.families.flatMap((f) => f.puzzles)}
            current={chosen}
            nameOf={(x) => x.name}
            onGo={setChosen}
          />
        </div>

        {error ? <p className="wb-verdict bad">{error}</p> : null}

        {result ? (
          <div className="kata-result">
            <p className={result.passed ? "wb-verdict ok" : "wb-verdict bad"}>
              {result.passed
                ? "That is what it prints."
                : "Not what it prints."}
            </p>
            {!result.passed ? (
              <div className="predict-compare">
                <div>
                  <p className="wb-walkthrough-note">You said</p>
                  <pre className="wb-stderr">{result.guess || "(nothing)"}</pre>
                </div>
                <div>
                  <p className="wb-walkthrough-note">It prints</p>
                  <pre className="wb-stderr">{result.expect}</pre>
                </div>
              </div>
            ) : null}
            {/* Either way: a right guess with no explanation leaves you
                unsure whether you knew it or guessed it. */}
            <p className="kata-bug">
              <strong>Why:</strong> {result.why}
            </p>
          </div>
        ) : null}

        {watching && result ? (
          <div className="wb-viz">
            <VizPanel
              getCode={() => puzzle.code}
              patternId={null}
              problemNumber={null}
              resetKey={puzzle.id}
              language={language}
            />
          </div>
        ) : null}
      </article>
    </div>
  );
}
