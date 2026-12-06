/**
 * Under a Gotchas card, once it is answered: two ways to see WHY the program prints what it does.
 *
 * "Walk through it" runs the card's program under the tracer (/api/visualize) and steps through it a line at a time:
 * the code with the next line marked, what the line before it changed, which names are the very same object, every
 * variable's value, and what has been printed so far - ending on where the program finished. The rules live in
 * lib/gotchaWalk.ts. Python, JavaScript and Dart (the languages the tracer reads).
 *
 * "Explain this code" is the app's own line-by-line reader (/api/explain), the same one Slides and Brain Drills use.
 *
 * The parent keys this by card, so nothing carries over to the next one.
 */

import { useEffect, useMemo, useRef, useState } from "react";

import { explainCode, visualizeCode } from "../api";
import { canExplain } from "../lib/brainRound";
import {
  canWalk,
  changeText,
  errorLine,
  frameTitle,
  sharedText,
  walkFrames,
  type WalkFrame,
} from "../lib/gotchaWalk";
import type { ExplainResult, VisualizeResult } from "../types";
import { WordsUsed } from "./WordsUsed";

type Props = { code: string; language: string };

export default function GotchaWalk({ code, language }: Props) {
  const walkable = canWalk(language);
  const explainable = canExplain(language as Parameters<typeof canExplain>[0]);
  const [walkOpen, setWalkOpen] = useState(false);
  const [explainOpen, setExplainOpen] = useState(false);
  if (!walkable && !explainable) return null;
  return (
    <div className="gq-learn">
      <div className="gq-learn-bar">
        {walkable ? (
          <button
            type="button"
            className={`ws-btn${walkOpen ? " on" : ""}`}
            aria-expanded={walkOpen}
            data-testid="gq-walk-btn"
            onClick={() => setWalkOpen((o) => !o)}
            title="Step through the program a line at a time and watch every variable"
          >
            {walkOpen ? "Hide the walk-through" : "Walk through it"}
          </button>
        ) : null}
        {explainable ? (
          <button
            type="button"
            className={`ws-btn${explainOpen ? " on" : ""}`}
            aria-expanded={explainOpen}
            data-testid="gq-explain-btn"
            onClick={() => setExplainOpen((o) => !o)}
            title="What every line of this program does, in plain English"
          >
            {explainOpen ? "Hide the explanation" : "Explain this code"}
          </button>
        ) : null}
      </div>
      {walkOpen ? <Walk code={code} language={language} /> : null}
      {explainOpen ? <Explain code={code} language={language} /> : null}
    </div>
  );
}

function Walk({ code, language }: Props) {
  const [result, setResult] = useState<VisualizeResult | "busy" | "down">("busy");
  const [i, setI] = useState(0);
  const alive = useRef(true);
  useEffect(() => {
    alive.current = true;
    visualizeCode({ code, language })
      .then((r) => alive.current && setResult(r))
      .catch(() => alive.current && setResult("down"));
    return () => {
      alive.current = false;
    };
  }, [code, language]);

  const frames: WalkFrame[] = useMemo(
    () => (result !== "busy" && result !== "down" && result.ok ? walkFrames(result, language) : []),
    [result, language],
  );

  if (result === "busy") return <p className="gq-run-note">Running it under the tracer…</p>;
  if (result === "down") return <p className="gq-run-note">Could not reach the app - is the API running?</p>;
  if (!result.ok || frames.length === 0) {
    return <p className="gq-run-note">{result.error || "The tracer could not step through this one."}</p>;
  }

  const last = frames.length - 1;
  const at = Math.min(i, last);
  const f = frames[at];
  const lines = code.split("\n");
  const err = f.done ? errorLine(result.error) : "";

  return (
    <section
      className="gq-walk"
      aria-label="Walk through the program"
      data-testid="gq-walk"
      onKeyDown={(e) => {
        // While you are in here, the arrows step the program. Stopped here so the card's own → (next card) never
        // fires mid-walk.
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        e.preventDefault();
        e.stopPropagation();
        setI(e.key === "ArrowRight" ? Math.min(last, at + 1) : Math.max(0, at - 1));
      }}
    >
      <div className="gq-walk-bar" role="group" aria-label="Step through">
        <button type="button" className="ws-btn" onClick={() => setI(Math.max(0, at - 1))} disabled={at === 0}>
          ‹ Back
        </button>
        <button
          type="button"
          className="ws-btn primary"
          onClick={() => setI(Math.min(last, at + 1))}
          disabled={at === last}
          data-testid="gq-walk-next"
          title="The next line (→ while you are in the walk-through; ← goes back)"
        >
          Next step ›
        </button>
        <button type="button" className="ws-btn" onClick={() => setI(last)} disabled={at === last}>
          Jump to the end
        </button>
        <button type="button" className="ws-btn" onClick={() => setI(0)} disabled={at === 0}>
          Start over
        </button>
        <span className="gq-walk-count">
          Step {at + 1} of {frames.length}
        </span>
      </div>

      <h5 className="gq-walk-title" data-testid="gq-walk-title">
        {frameTitle(f, result.error)}
      </h5>

      <ol className="gq-walk-code" aria-label="The program">
        {lines.map((text, n) => {
          const now = !f.done && f.line === n + 1;
          return (
            <li key={n} className={now ? "now" : undefined} aria-current={now ? "step" : undefined}>
              <span className="gq-walk-mark" aria-hidden="true">
                {now ? "▶" : ""}
              </span>
              <span className="gq-walk-n">{n + 1}</span>
              <code>{text || " "}</code>
            </li>
          );
        })}
      </ol>

      {at > 0 ? (
        <div className="gq-walk-changes" data-testid="gq-walk-changes">
          <span className="gq-walk-label">{f.done ? "The last line did" : "The line before did"}</span>
          {f.changes.length ? (
            <ul>
              {f.changes.map((c) => (
                <li key={c.name}>
                  <code>{changeText(c)}</code>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gq-walk-none">
              {f.func !== frames[at - 1].func || frames[at - 1].returned !== null
                ? "Moved to another function, so these are its own variables."
                : "No variable changed."}
            </p>
          )}
        </div>
      ) : null}

      {f.shared.map((g) => (
        <p key={g.names.join(",")} className="gq-walk-shared" data-testid="gq-walk-shared">
          {sharedText(g)}
        </p>
      ))}

      <div className="gq-walk-vars">
        <span className="gq-walk-label">{f.func ? `Variables inside ${f.func}()` : "Variables"}</span>
        {f.vars.length ? (
          <table>
            <tbody>
              {f.vars.map((v) => {
                const changed = f.changes.some((c) => c.name === v.name && c.how !== "gone");
                return (
                  <tr key={v.name} className={changed ? "changed" : undefined}>
                    <th scope="row">{v.name}</th>
                    <td>
                      <code>{v.text}</code>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          <p className="gq-walk-none">None yet.</p>
        )}
      </div>

      {f.printed !== null ? (
        <div className="gq-walk-out">
          <span className="gq-walk-label">{f.done ? "It printed" : "Printed so far"}</span>
          {f.printed ? <pre>{f.printed}</pre> : <p className="gq-walk-none">Nothing yet.</p>}
        </div>
      ) : null}
      {err ? <pre className="gq-run-text err">{err}</pre> : null}
      {result.truncated && f.done ? (
        <p className="gq-run-note">The tracer stopped after {frames.length - 1} steps; the end shown is that point.</p>
      ) : null}
    </section>
  );
}

function Explain({ code, language }: Props) {
  const [got, setGot] = useState<ExplainResult | "busy" | "down">("busy");
  const alive = useRef(true);
  useEffect(() => {
    alive.current = true;
    explainCode(code, language)
      .then((r) => alive.current && setGot(r))
      .catch(() => alive.current && setGot("down"));
    return () => {
      alive.current = false;
    };
  }, [code, language]);

  if (got === "busy") return <p className="gq-run-note">Reading the code…</p>;
  if (got === "down") return <p className="gq-run-note">Couldn’t reach the explainer - is the API running?</p>;
  return (
    <section className="gq-explain" aria-label="What this code does" data-testid="gq-explain">
      <p className="explain-summary">{got.summary}</p>
      {got.error_note ? <p className="explain-note bad">{got.error_note}</p> : null}
      {got.lines.length > 0 ? (
        <div className="explain-lines">
          {got.lines.map((L, n) => (
            <div key={`${L.line}-${n}`} className="explain-row" style={{ paddingLeft: 10 + L.depth * 18 }}>
              <code className="explain-code">{L.source || " "}</code>
              <span className="explain-text">{L.text}</span>
            </div>
          ))}
        </div>
      ) : null}
      {got.output_notes.length > 0 ? (
        <div className="explain-output">
          <div className="explain-output-title">Why the output looks like this</div>
          {got.output_notes.map((t, n) => (
            <p key={n} className="explain-note">
              {t}
            </p>
          ))}
        </div>
      ) : null}
      <WordsUsed words={got.words} scope="gotchas" />
    </section>
  );
}
