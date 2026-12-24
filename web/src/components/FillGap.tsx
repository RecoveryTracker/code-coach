/**
 * Fill the gap: a Workbook program with pieces missing. Each page goes from one gap to most of the program, and then on
 * to the Workbook's empty box. Which pieces go, and the check, are in code_coach/fillgap; the rules here in lib/fillgap.ts.
 *
 * Momentum `fillgap` is paid when a step is passed for the first time (never with a piece shown).
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { checkGaps, fetchFillGap, fetchGapRound, gapPiece } from "../api";
import { tokenize, type Syntax } from "../lib/codeColors";
import {
  after,
  boxWidth,
  checksOf,
  firstPage,
  firstStep,
  neighbour,
  nextEmpty,
  pageLabel,
  sections,
  verdict,
  type GapCheck,
  type GapOverview,
  type GapPage,
  type GapRound,
} from "../lib/fillgap";
import { award } from "../lib/momentum";
import { ItemChase } from "./ChaseMarks";
import { PracticeFolder } from "./PracticeFolder";
import "../styles/gotchas.css";
import "../styles/breakit.css";
import "../styles/fillgap.css";

const UNREACHABLE = "Could not reach the app - is the API running?";
const lastKey = (language: string) => `code-coach:fillgap-page:${language}`;

function readLast(language: string): string | null {
  try {
    return localStorage.getItem(lastKey(language));
  } catch {
    return null;
  }
}

export default function FillGap({ language, onWorkbook }: { language: string; onWorkbook: (pageId: string) => void }) {
  const [data, setData] = useState<GapOverview | null>(null);
  const [error, setError] = useState("");
  const [at, setAt] = useState<{ page: string; step: number; turn: number } | null>(null);

  useEffect(() => {
    let live = true;
    setData(null);
    setError("");
    fetchFillGap(language)
      .then((d) => {
        if (!live) return;
        const id = firstPage(d.pages, readLast(d.language));
        const page = d.pages.find((p) => p.id === id);
        setData(d);
        setAt(page ? { page: page.id, step: firstStep(page), turn: 0 } : null);
      })
      .catch(() => live && setError(UNREACHABLE));
    return () => {
      live = false;
    };
  }, [language]);

  if (error) return <div className="bi-page"><p className="bi-note bad">{error}</p></div>;
  if (!data) return <div className="bi-page"><p className="bi-note">Loading…</p></div>;
  const page = data.pages.find((p) => p.id === at?.page);
  if (!page || !at) {
    return (
      <div className="bi-page">
        <h2>Fill the gap</h2>
        <p className="bi-note">There are no programs for {data.language_name} yet. Pick another language at the top.</p>
      </div>
    );
  }

  const open = (id: string | null) => {
    const next = data.pages.find((p) => p.id === id);
    if (!next) return;
    setAt({ page: next.id, step: firstStep(next), turn: 0 });
    try {
      localStorage.setItem(lastKey(data.language), next.id);
    } catch {
      /* only a convenience */
    }
  };
  const passed = (id: string, steps: boolean[]) =>
    setData((d) => d && { ...d, pages: d.pages.map((p) => (p.id === id ? { ...p, passed: steps } : p)) });
  const before = neighbour(data.pages, page.id, -1);
  const next = neighbour(data.pages, page.id, 1);

  return (
    <div className="bi-page fg-page">
      <header className="bi-head">
        <h2>Fill the gap</h2>
        <p>A working program with pieces missing. Put them back; anything that works is right.</p>
      </header>
      <div className="fg-nav">
        <select aria-label="Page" value={page.id} onChange={(e) => open(e.target.value)}>
          {sections(data.pages).map((s) => (
            <optgroup key={s.tier} label={s.tier[0].toUpperCase() + s.tier.slice(1)}>
              {s.pages.map((p) => (
                <option key={p.id} value={p.id}>{pageLabel(p)}</option>
              ))}
            </optgroup>
          ))}
        </select>
        <button type="button" className="ws-btn" disabled={!before} onClick={() => open(before)}>‹ Back</button>
        <button type="button" className="ws-btn" disabled={!next} onClick={() => open(next)}>Next page ›</button>
      </div>
      <h3>
        {page.name}{" "}
        <ItemChase
          kind="fillgap"
          id={`${data.language}:${page.id}`}
          name={page.name}
          where={`Fill the gap · ${data.language_name}`}
          checks={checksOf(page)}
          line={`${checksOf(page)} of ${data.steps.length} steps passed`}
        />
      </h3>
      <div className="fg-steps" role="group" aria-label="Steps">
        {data.steps.map((s, i) => (
          <button
            key={s.name}
            type="button"
            className={`fg-step${i === at.step ? " on" : ""}${page.passed[i] ? " done" : ""}`}
            aria-pressed={i === at.step}
            title={s.asks}
            onClick={() => setAt({ page: page.id, step: i, turn: 0 })}
          >
            {s.name}{page.passed[i] ? " ✓" : ""}
          </button>
        ))}
      </div>
      <PracticeFolder files={data.files} />
      <Program
        key={`${data.language}:${page.id}:${at.step}:${at.turn}`}
        language={data.language}
        page={page}
        step={at.step}
        turn={at.turn}
        steps={data.steps.length}
        syntax={data.syntax}
        onPassed={(steps) => passed(page.id, steps)}
        onStep={(step) => setAt({ page: page.id, step, turn: 0 })}
        onAnother={() => setAt({ ...at, turn: at.turn + 1 })}
        onWorkbook={() => onWorkbook(page.id)}
      />
    </div>
  );
}

/** Code between two gaps, coloured. */
function Around({ code, syntax }: { code: string; syntax: Syntax }) {
  const runs = useMemo(() => tokenize(code, syntax), [code, syntax]);
  return <>{runs.map((r, i) => <span key={i} className={`tk-${r.kind}`}>{r.text}</span>)}</>;
}

function Program({ language, page, step, turn, steps, syntax, onPassed, onStep, onAnother, onWorkbook }: {
  language: string;
  page: GapPage;
  step: number;
  turn: number;
  steps: number;
  syntax: Syntax;
  onPassed: (steps: boolean[]) => void;
  onStep: (step: number) => void;
  onAnother: () => void;
  onWorkbook: () => void;
}) {
  const [round, setRound] = useState<GapRound | null>(null);
  const [typed, setTyped] = useState<string[]>([]);
  const [gap, setGap] = useState(0);
  const [helped, setHelped] = useState(false);
  const [hint, setHint] = useState("");
  const [result, setResult] = useState<GapCheck | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const boxes = useRef<(HTMLInputElement | null)[]>([]);
  const onward = useRef<HTMLButtonElement | null>(null);
  const live = useRef(true);
  const where = useMemo(() => ({ language, page: page.id, step, turn }), [language, page.id, step, turn]);

  useEffect(() => {
    live.current = true;
    fetchGapRound(where)
      .then((r) => {
        if (!live.current) return;
        setRound(r);
        setTyped(r.around.slice(1).map(() => ""));
      })
      .catch(() => live.current && setError(UNREACHABLE));
    return () => {
      live.current = false;
    };
  }, [where]);
  useEffect(() => {
    if (round) boxes.current[0]?.focus();
  }, [round]);
  const done = result?.passed ?? false;
  useEffect(() => {
    if (done) onward.current?.focus();
  }, [done]);

  const run = useCallback(async (job: () => Promise<void>) => {
    setBusy(true);
    setError("");
    try {
      await job();
    } catch {
      if (live.current) setError(UNREACHABLE);
    } finally {
      if (live.current) setBusy(false);
    }
  }, []);

  if (!round) return <p className={error ? "bi-note bad" : "bi-note"}>{error || "Loading…"}</p>;

  const empty = nextEmpty(typed, gap);
  const type = (i: number, value: string) => {
    setTyped((t) => t.map((x, j) => (j === i ? value : x)));
    setHint("");
    setResult(null);
  };
  const check = () =>
    run(async () => {
      const got = await checkGaps({ ...where, typed, helped });
      if (got.new) award("fillgap", `${language}:${page.id}:${step}`);
      if (!live.current) return;
      setResult(got);
      setHint("");
      if (got.passed) onPassed(got.steps);
    });
  const ask = (show: boolean) =>
    run(async () => {
      const got = await gapPiece({ ...where, typed, gap, show });
      if (!live.current) return;
      if (show) {
        type(gap, got.text);
        setHelped(true);
      }
      setHint(got.hint);
      boxes.current[gap]?.focus();
    });
  const enter = () => {
    if (busy || done) return;
    if (empty !== null) boxes.current[empty]?.focus();
    else void check();
  };
  const then = after(step, steps, helped);
  const many = typed.length > 1;

  return (
    <section className="fg-stage">
      <p className="fg-teaches">{round.teaches}</p>
      <p className="fg-prompt">{round.prompt}</p>
      <div className="bi-code">
        <pre className="gq-code fg-code">
          <code>
            {round.around.map((code, i) => (
              <span key={i}>
                <Around code={i === round.around.length - 1 ? code.trimEnd() : code} syntax={syntax} />
                {i < typed.length && (
                  <input
                    ref={(el) => {
                      boxes.current[i] = el;
                    }}
                    className={`fg-gap${many && i === gap && !done ? " on" : ""}${done ? " right" : ""}`}
                    style={{ width: `${boxWidth(typed[i])}ch` }}
                    aria-label={`Gap ${i + 1} of ${typed.length}`}
                    value={typed[i]}
                    readOnly={done}
                    maxLength={200}
                    spellCheck={false}
                    autoComplete="off"
                    autoCapitalize="off"
                    autoCorrect="off"
                    onFocus={() => {
                      if (i !== gap) setHint("");
                      setGap(i);
                    }}
                    onChange={(e) => type(i, e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.nativeEvent.isComposing) {
                        e.preventDefault();
                        enter();
                      }
                    }}
                  />
                )}
              </span>
            ))}
          </code>
        </pre>
      </div>
      {round.expect && (
        <div className="fg-expect">
          <span>It has to print</span>
          <pre>{round.expect}</pre>
        </div>
      )}

      {!done && (
        <div className="fg-buttons">
          <button type="button" className="ws-btn primary" disabled={busy || empty !== null} onClick={() => void check()}>
            {busy ? "Running…" : "Check"}
          </button>
          <button type="button" className="ws-btn" disabled={busy} onClick={() => void ask(false)}>Hint</button>
          <button type="button" className="ws-btn" disabled={busy} onClick={() => void ask(true)}>Show this piece</button>
          <span className="fg-keys">
            {many ? "Tab moves between gaps. Hint and Show are for the gap you are in." : "Enter checks it."}
          </span>
        </div>
      )}
      <div aria-live="polite">
        {hint && <p className="bi-note">{hint}</p>}
        {error && <p className="bi-note bad">{error}</p>}
        {result && <p className={`fg-verdict ${result.passed ? "good" : "bad"}`}>{verdict(result, helped)}</p>}
      </div>
      {result && !result.passed && (
        <div className="fg-expect">
          <span>{result.failed_to_run ? "What went wrong" : "It printed"}</span>
          <pre>{(result.failed_to_run ? result.stderr || result.stdout : result.stdout) || "(nothing)"}</pre>
        </div>
      )}
      {done && (
        <div className="fg-buttons">
          <button
            ref={onward}
            type="button"
            className="ws-btn primary"
            onClick={() => (then.kind === "step" ? onStep(then.step) : then.kind === "workbook" ? onWorkbook() : onAnother())}
          >
            {then.kind === "step" ? "Next: more gaps" : then.kind === "workbook" ? "Write one from nothing" : "Another program"}
          </button>
          {then.kind !== "again" && round.programs > 1 && (
            <button type="button" className="ws-btn" onClick={onAnother}>Another like this</button>
          )}
        </div>
      )}
    </section>
  );
}
