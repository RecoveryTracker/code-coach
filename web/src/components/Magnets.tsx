/**
 * Code magnets: the lines of a working program, shuffled.
 *
 * The forms ask you to write a function from nothing. The typing drills ask
 * you to copy a shape until your hands know it. This asks the thing in
 * between, which is oddly harder: here are the exact lines of a program that
 * works, in the wrong order — put them back.
 *
 * Built in labelled stages rather than one list
 * ---------------------------------------------
 * The program area is divided into the stages the program goes through —
 * "define the function", "call it and show the answer" — and each line goes
 * under the stage it belongs to.
 *
 * Those are subgoal labels, and they are the one part of this app with
 * direct research behind them. Students given subgoal labels on a Parsons
 * problem do measurably better than students asked to invent their own or
 * given none: better immediately, better a week later, and better on a task
 * they have not seen. So the labels are given rather than asked for.
 *
 * What is not given is how many lines a stage holds. The server sends the
 * labels and keeps the counts, because "this one takes three lines" answers
 * a good part of the puzzle. A stage takes as many as you put in it.
 *
 * Placing rather than dragging. Drag and drop is the obvious interface and
 * the wrong one here: it needs a mouse and it needs aim, so getting a line
 * into position becomes a test of the pointer rather than of whether you
 * know where the line goes. Clicking a stage selects it, clicking a magnet
 * drops it there, and the arrows move it within the stage — all of which
 * work from the keyboard, which matters in an app about typing.
 *
 * Marked by running it, not by comparing your order with the reference.
 * There is always more than one arrangement that works — a function
 * declaration is hoisted, two independent statements can go either way round
 * — and marking those wrong would teach you to guess at the author's
 * preference rather than at what the language does.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { checkMagnet, fetchMagnets } from "../api";
import { LAST_KEYS } from "../lastKeys";
import { award } from "../lib/momentum";
import type { MagnetCheck, MagnetList, MagnetPuzzle } from "../types";
import { languageName } from "../lib/languageNames";
import {
  emptySlots,
  cluesLabel,
  hintPress,
  hintStatus,
  isHintKey,
  mistakes,
  isOutputKey,
  linesLabel,
  stageMarks,
  type Bin,
  type Piece,
} from "../lib/magnets";
import { ItemChase } from "./ChaseMarks";
import NextButton from "./NextButton";

/** Which puzzle you were on. */
const LAST_KEY = LAST_KEYS.magnets;

/**
 * Which to offer next: fewest goes, and of those the longest ago.
 * Same rule as every other mode here, for the same reason.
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

/** Only the puzzles in this language, and no headings left empty by that. */
function inLanguage(list: MagnetList | null, language: string): MagnetList["families"] {
  return (list?.families ?? [])
    .map((f) => ({ ...f, magnets: f.magnets.filter((m) => m.language === language) }))
    .filter((f) => f.magnets.length > 0);
}

/**
 * Only the language picked in the top bar, like Bug Hunt: every language's
 * puzzles in one list is four languages' worth of list for someone learning
 * one, and the picker is where the language is chosen for every screen.
 */
export default function Magnets({ language }: { language: string }) {
  const [list, setList] = useState<MagnetList | null>(null);
  const [chosen, setChosen] = useState("");
  const [tray, setTray] = useState<Piece[]>([]);
  const [bins, setBins] = useState<Bin[]>([]);
  const [active, setActive] = useState(0);
  const [result, setResult] = useState<MagnetCheck | null>(null);
  const [checking, setChecking] = useState(false);
  const [hints, setHints] = useState(0);
  const [revealed, setRevealed] = useState(0);
  const [clean, setClean] = useState(false);
  const [showOut, setShowOut] = useState(false);
  const [outUsed, setOutUsed] = useState(false);
  const [round, setRound] = useState(0);
  const [error, setError] = useState("");

  /* Read by load() at the moment the list arrives, so a reload for another
     go does not need to be rebuilt every time the language changes. */
  const languageRef = useRef(language);
  languageRef.current = language;

  const load = useCallback((keepOn?: string) => {
    return fetchMagnets().then((data) => {
      setList(data);
      const all = inLanguage(data, languageRef.current).flatMap((f) => f.magnets);
      let want = keepOn ?? "";
      if (!want) {
        try {
          want = localStorage.getItem(LAST_KEY) ?? "";
        } catch {
          /* a blocked store is not worth interrupting practice for */
        }
      }
      const start = all.find((m) => m.id === want) ?? nextUp(all);
      if (start) setChosen(start.id);
      return data;
    });
  }, []);

  useEffect(() => {
    load().catch((e: unknown) =>
      setError(e instanceof Error ? e.message : String(e)),
    );
  }, [load]);

  const shown = useMemo(() => inLanguage(list, language), [list, language]);

  const puzzle = useMemo(
    () => shown.flatMap((f) => f.magnets).find((m) => m.id === chosen) ?? null,
    [shown, chosen],
  );

  /* Switching language with a puzzle open: it is no longer on the list, so
     move to this language's next one. */
  useEffect(() => {
    if (!list) return;
    const here = shown.flatMap((f) => f.magnets);
    if (!here.some((m) => m.id === chosen)) setChosen(nextUp(here)?.id ?? "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [language, list]);

  /* Keyed on the id rather than the object: the list is rebuilt after a
     pass, which changes the object's identity, and an effect watching the
     object would fire and clear the board it just set. */
  useEffect(() => {
    if (!puzzle) return;
    setTray(
      puzzle.pieces.map((text, i) => ({
        key: i,
        text,
        stage: puzzle.slots?.[i]?.stage ?? 0,
        at: puzzle.slots?.[i]?.at ?? i,
      })),
    );
    setBins(
      puzzle.labels.map((label, i) => ({
        label,
        size: puzzle.sizes?.[i] ?? 0,
        pieces: [],
      })),
    );
    setActive(0);
    setResult(null);
    setHints(0);
    setRevealed(0);
    setClean(false);
    setShowOut(false);
    setOutUsed(false);
    try {
      localStorage.setItem(LAST_KEY, puzzle.id);
    } catch {
      /* same */
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chosen, round]);

  /* Hint: one more wrong magnet marked per press. Nothing moves, the right
     place is never shown, and any change to the arrangement clears the marks. */
  const wrong = useMemo(() => mistakes({ tray, bins }), [tray, bins]);
  useEffect(() => {
    setRevealed(0);
    setClean(false);
  }, [tray, bins]);
  const solved = !!result?.passed;
  const giveHint = useCallback(() => {
    if (solved) return;
    const next = hintPress({ tray, bins }, { revealed, clean, hints });
    setRevealed(next.revealed);
    setClean(next.clean);
    setHints(next.hints);
  }, [solved, revealed, clean, hints, tray, bins]);
  const marked = useMemo(() => new Set(wrong.slice(0, revealed)), [wrong, revealed]);

  const toggleOutput = useCallback(() => {
    setShowOut((v) => !v);
    setOutUsed(true);
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (isHintKey(e)) {
        e.preventDefault();
        giveHint();
      } else if (isOutputKey(e)) {
        e.preventDefault();
        toggleOutput();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [giveHint, toggleOutput]);

  const marks = useMemo(() => stageMarks({ tray, bins }), [tray, bins]);

  const place = (piece: Piece) => {
    setTray((was) => was.filter((p) => p.key !== piece.key));
    setBins((was) =>
      was.map((bin, i) =>
        i === active ? { ...bin, pieces: [...bin.pieces, piece] } : bin,
      ),
    );
    setResult(null);
  };

  const takeBack = (piece: Piece) => {
    setBins((was) =>
      was.map((bin) => ({
        ...bin,
        pieces: bin.pieces.filter((p) => p.key !== piece.key),
      })),
    );
    setTray((was) => [...was, piece]);
    setResult(null);
  };

  const move = (binIndex: number, at: number, by: number) => {
    setBins((was) =>
      was.map((bin, i) => {
        if (i !== binIndex) return bin;
        const to = at + by;
        if (to < 0 || to >= bin.pieces.length) return bin;
        const next = [...bin.pieces];
        [next[at], next[to]] = [next[to], next[at]];
        return { ...bin, pieces: next };
      }),
    );
    setResult(null);
  };

  /** Every line, stages read in order — which is the program. */
  const assembled = useMemo(
    () => bins.flatMap((bin) => bin.pieces.map((p) => p.text)),
    [bins],
  );

  const check = useCallback(async () => {
    if (!puzzle || checking) return;
    setChecking(true);
    setError("");
    try {
      const got = await checkMagnet({
        magnet_id: puzzle.id,
        lines: assembled,
      });
      setResult(got);
      if (got.passed) {
        award("magnets", puzzle.id);
        setList((was) =>
          was
            ? {
                ...was,
                families: was.families.map((f) => ({
                  ...f,
                  magnets: f.magnets.map((m) =>
                    m.id === puzzle.id
                      ? { ...m, done: got.done, last: new Date().toISOString() }
                      : m,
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
  }, [puzzle, assembled, checking]);

  /* Another go means another jumble, which has to come from the server —
     the finished order is not in the payload, and a reshuffle on this side
     could only reorder what it already has. */
  const again = useCallback(() => {
    if (!puzzle) return;
    setResult(null);
    load(puzzle.id)
      .then(() => setRound((n) => n + 1))
      .catch((e: unknown) =>
      setError(e instanceof Error ? e.message : String(e)),
    );
  }, [puzzle, load]);

  const leastDone = useMemo(
    () => nextUp(shown.flatMap((f) => f.magnets)),
    [shown],
  );

  if (error && !list) {
    return <div className="lessons-empty">Could not load these: {error}</div>;
  }
  if (!list) return <div className="lessons-empty">Loading…</div>;
  if (!shown.length) {
    /* Say which languages do have puzzles rather than show an empty screen
       that looks broken. Taken from the list, so it cannot fall out of step. */
    const have = [...new Set(list.families.flatMap((f) => f.magnets.map((m) => m.language)))]
      .map((l) => languageName(l))
      .join(", ");
    return (
      <div className="lessons-empty" data-testid="magnets-none">
        No Magnets in this language yet. There are puzzles in {have} —
        switch the language at the top to try them.
      </div>
    );
  }
  if (!puzzle) return <div className="lessons-empty">Loading…</div>;

  return (
    <div className="lessons-wrap">
      <nav className="lessons-list">
        <h2>Magnets</h2>
        <p className="lessons-intro">
          The lines of a program that works, in the wrong order. Put them
          back under the stage each one belongs to. It is marked by running
          what you built, so any arrangement that prints the right thing is
          right.
        </p>
        {leastDone && leastDone.id !== chosen ? (
          <button
            type="button"
            className="ws-btn kata-next"
            onClick={() => setChosen(leastDone.id)}
            title={
              leastDone.done
                ? `${leastDone.name} — done ${leastDone.done} so far, and `
                  + `the longest ago of those`
                : `${leastDone.name} — not tried yet`
            }
          >
            Next up: {leastDone.name}
          </button>
        ) : null}
        {shown.map((family) => (
          <div key={family.name} className="wb-section">
            <h4 className="wb-section-head">
              {family.name}
              <span className="wb-section-count">{family.magnets.length}</span>
            </h4>
            {family.magnets.map((m: MagnetPuzzle) => (
              <button
                key={m.id}
                type="button"
                className={`lessons-pick${m.id === chosen ? " on" : ""}`}
                onClick={() => setChosen(m.id)}
              >
                <span className="lessons-pick-name">{m.name}</span>
                {m.done ? (
                  <span className="lessons-pick-blurb">done {m.done}&#215;</span>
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
              {languageName(puzzle.language)}
            </span>
            <ItemChase kind="magnets" id={puzzle.id} name={puzzle.name} where="Magnets" checks={puzzle.done} />
          </h3>
        </header>

        <p className="lessons-blurb">{puzzle.note}</p>

        {showOut ? (
          <div className="magnet-goal" data-testid="magnet-goal">
            <p className="wb-walkthrough-note">It should print</p>
            <pre className="wb-stderr">{puzzle.expect}</pre>
          </div>
        ) : null}

        <div className="magnet-board">
          <div className="magnet-side">
            <p className="wb-prompt">
              Loose magnets
              {tray.length ? ` (${tray.length})` : " — all placed"}
            </p>
            <div className="magnet-tray">
              {tray.map((piece) => (
                <button
                  key={piece.key}
                  type="button"
                  className="magnet"
                  onClick={() => place(piece)}
                  title={
                    bins.length
                      ? `Put this under "${bins[active]?.label}"`
                      : "Place this line"
                  }
                >
                  <code>{piece.text}</code>
                </button>
              ))}
              {!tray.length ? (
                <p className="magnet-empty">
                  Every piece is placed. Check it, or move lines around.
                </p>
              ) : null}
            </div>
          </div>

          <div className="magnet-side">
            <p className="wb-prompt">Your program, stage by stage</p>
            {bins.map((bin, binIndex) => (
              <section
                key={bin.label}
                className={`magnet-stage${binIndex === active ? " on" : ""}`}
              >
                <button
                  type="button"
                  className="magnet-stage-head"
                  onClick={() => setActive(binIndex)}
                  aria-pressed={binIndex === active}
                  title="Put the next magnet here"
                >
                  <span className="magnet-stage-name">
                    {result && !result.passed ? (
                      <span
                        className={`magnet-mark ${marks[binIndex] ? "ok" : "bad"}`}
                        data-testid="stage-mark"
                        data-ok={marks[binIndex] ? "1" : "0"}
                        aria-label={marks[binIndex] ? "right lines" : "holds a wrong line"}
                      >
                        {marks[binIndex] ? "\u2713" : "\u2717"}
                      </span>
                    ) : null}
                    {bin.label}
                    <span className="magnet-stage-size" data-testid="stage-size">
                      {" "}
                      &middot; {linesLabel(bin.size)}
                    </span>
                  </span>
                  {binIndex === active ? (
                    <span className="magnet-stage-note">next goes here</span>
                  ) : null}
                </button>
                <ol className="magnet-program">
                  {bin.pieces.map((piece, i) => (
                    <li
                      key={piece.key}
                      className={marked.has(piece.key) ? "magnet-wrong" : undefined}
                      data-wrong={marked.has(piece.key) ? "1" : undefined}
                    >
                      <code className="magnet-line">{piece.text}</code>
                      {marked.has(piece.key) ? (
                        <span className="magnet-wrong-note">{"\u2717"} This line is in the wrong place</span>
                      ) : null}
                      <span className="magnet-controls">
                        <button
                          type="button"
                          className="ws-btn magnet-move"
                          onClick={() => move(binIndex, i, -1)}
                          disabled={i === 0}
                          title="Move up"
                          aria-label={`Move ${piece.text} up`}
                        >
                          ↑
                        </button>
                        <button
                          type="button"
                          className="ws-btn magnet-move"
                          onClick={() => move(binIndex, i, 1)}
                          disabled={i === bin.pieces.length - 1}
                          title="Move down"
                          aria-label={`Move ${piece.text} down`}
                        >
                          ↓
                        </button>
                        <button
                          type="button"
                          className="ws-btn magnet-move"
                          onClick={() => takeBack(piece)}
                          title="Take it back"
                          aria-label={`Remove ${piece.text}`}
                        >
                          ×
                        </button>
                      </span>
                    </li>
                  ))}
                  {Array.from({ length: emptySlots(bin) }, (_, n) => (
                    <li key={`slot-${n}`} className="magnet-slot" data-testid="magnet-slot">
                      {n === 0 && !bin.pieces.length
                        ? binIndex === active
                          ? "Click a magnet to put it here."
                          : "Empty"
                        : ""}
                    </li>
                  ))}
                </ol>
              </section>
            ))}
          </div>
        </div>

        <div className="wb-actions">
          <button
            type="button"
            className={`ws-btn primary${result ? " on" : ""}`}
            onClick={() => (result ? setResult(null) : void check())}
            disabled={checking || tray.length > 0 || !assembled.length}
            aria-pressed={!!result}
            title={
              result
                ? "Click again to hide the result"
                : tray.length
                ? "Every magnet has to be placed first"
                : "Run it and see what it prints"
            }
          >
            {checking ? "Running…" : "Check"}
          </button>
          <button
            type="button"
            className="ws-btn"
            onClick={giveHint}
            disabled={solved}
            data-testid="magnet-hint"
            title="Mark one more wrongly placed line (H). Nothing moves."
          >
            Hint (H){hints ? ` \u00b7 ${hints}` : ""}
          </button>
          <button
            type="button"
            className="ws-btn"
            onClick={toggleOutput}
            aria-pressed={showOut}
            data-testid="magnet-output"
            title="Show or hide what the program should print (O)"
          >
            {showOut ? "Hide the output (O)" : "Show the output (O)"}
          </button>
          <button
            type="button"
            className="ws-btn"
            onClick={again}
            title="Jumble them again and go once more — the next go is the point"
          >
            Again
          </button>
          <NextButton
            items={shown.flatMap((f) => f.magnets)}
            current={chosen}
            nameOf={(x) => x.name}
            onGo={setChosen}
          />
        </div>

        {!solved && (revealed > 0 || clean) ? (
          <p className="wb-walkthrough-note" data-testid="hint-status">
            {revealed >= wrong.length || clean
              ? hintStatus({ tray, bins }, revealed)
              : `${revealed} wrong ${revealed === 1 ? "line" : "lines"} marked. Press Hint for another.`}
          </p>
        ) : null}

        {error ? <p className="wb-verdict bad">{error}</p> : null}

        {result ? (
          <div className="kata-result">
            <p className={result.passed ? "wb-verdict ok" : "wb-verdict bad"}>
              {result.passed
                ? `That runs and prints exactly that - solved ${cluesLabel(hints, outUsed)}. Done ${result.done}×.`
                : result.broke
                  ? result.broke
                  : "It ran, and printed something else."}
            </p>
            {!result.passed && marks.some((ok) => !ok) ? (
              <p className="wb-walkthrough-note" data-testid="stage-feedback">
                Stages marked {"\u2717"} hold a wrong line.
              </p>
            ) : null}
            {!result.passed && !result.broke ? (
              <div className="predict-compare">
                <div>
                  <p className="wb-walkthrough-note">Yours printed</p>
                  <pre className="wb-stderr">
                    {result.printed || "(nothing)"}
                  </pre>
                </div>
                <div>
                  <p className="wb-walkthrough-note">It should print</p>
                  <pre className="wb-stderr">{result.expect}</pre>
                </div>
              </div>
            ) : null}
            {result.passed && result.why ? (
              <p className="kata-bug">
                <strong>Why that order:</strong> {result.why}
              </p>
            ) : null}
          </div>
        ) : null}
      </article>
    </div>
  );
}
