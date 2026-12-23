/**
 * Break it: a function, what it promises, and a box to call it from. Find the input that makes it break the promise,
 * then find a smaller one. Rounds and checking are in code_coach/breakit; the rules here are in lib/breakit.ts.
 *
 * Momentum `breakit` is paid the first time a crack is found (never for one you asked to be shown).
 */

import { useCallback, useEffect, useRef, useState } from "react";

import { breakItHint, breakItShow, breakItTry, fetchBreakIt } from "../api";
import {
  firstRound,
  goalLine,
  helpFor,
  isDone,
  isSmallest,
  marks,
  marksLabel,
  nextRound,
  verdict,
  worth,
  type BreakCrack,
  type BreakOverview,
  type BreakRound,
  type BreakTry,
} from "../lib/breakit";
import { languageName } from "../lib/languageNames";
import { award } from "../lib/momentum";
import { CodeBlock } from "./GotchaCode";
import "../styles/gotchas.css";
import "../styles/breakit.css";

const UNREACHABLE = "Could not reach the app - is the API running?";
const lastKey = (language: string) => `code-coach:breakit-round:${language}`;

function readLast(language: string): string | null {
  try {
    return localStorage.getItem(lastKey(language));
  } catch {
    return null;
  }
}

export default function BreakIt({
  language,
  onChangeLanguage,
}: {
  language: string;
  onChangeLanguage?: (id: string) => void;
}) {
  const [data, setData] = useState<BreakOverview | null>(null);
  const [error, setError] = useState("");
  const [openId, setOpenId] = useState<string | null>(null);

  const load = useCallback(
    async (pick: boolean) => {
      try {
        const d = await fetchBreakIt(language);
        setData(d);
        setError("");
        if (pick) setOpenId(firstRound(d.rounds, readLast(d.language)));
      } catch {
        setError(UNREACHABLE);
      }
    },
    [language],
  );
  useEffect(() => {
    setData(null);
    void load(true);
  }, [load]);

  const open = (id: string) => {
    setOpenId(id);
    try {
      if (data) localStorage.setItem(lastKey(data.language), id);
    } catch {
      /* only a convenience */
    }
  };

  if (error) return <div className="bi-page"><p className="bi-note bad">{error}</p></div>;
  if (!data) return <div className="bi-page"><p className="bi-note">Loading…</p></div>;

  if (!data.rounds.length) {
    return (
      <div className="bi-page">
        <h2>Break it</h2>
        <p className="bi-note">No rounds for {languageName(language)} yet.</p>
        {["python", "javascript"].map((id) => (
          <button key={id} type="button" className="ws-btn" onClick={() => onChangeLanguage?.(id)}>
            Switch to {languageName(id)}
          </button>
        ))}
      </div>
    );
  }

  const round = data.rounds.find((r) => r.id === openId) ?? data.rounds[0];
  const replace = (r: BreakRound) =>
    setData((d) => (d ? { ...d, rounds: d.rounds.map((x) => (x.id === r.id ? r : x)) } : d));
  const collected = data.kit.filter((k) => k.found).length;

  return (
    <div className="bi-page">
      <header className="bi-head">
        <h2>Break it</h2>
        <p>
          This code looks fine. It isn&apos;t. Find an input that makes it break its promise, then find a smaller one.
        </p>
      </header>
      <div className="bi-cols">
        <nav className="bi-list" aria-label="Rounds">
          {data.rounds.map((r) => (
            <button
              key={r.id}
              type="button"
              className={`bi-pick${r.id === round.id ? " on" : ""}${isDone(r) ? " done" : ""}`}
              aria-current={r.id === round.id ? "true" : undefined}
              onClick={() => open(r.id)}
            >
              <span>{r.title}</span>
              <span className="bi-marks" aria-label={marksLabel(r)} role="img" title={marksLabel(r)}>
                {marks(r)}
              </span>
            </button>
          ))}
        </nav>
        <Stage
          key={round.id}
          round={round}
          syntax={data.syntax}
          onRound={replace}
          onFound={() => void load(false)}
          next={nextRound(data.rounds, round.id)}
          onNext={open}
        />
      </div>
      <details className="bi-kit">
        <summary>
          Your breaker&apos;s kit: {collected} of {data.kit.length} ideas
        </summary>
        <ul>
          {data.kit.map((k) => (
            <li key={k.name} className={k.found ? "found" : ""}>
              <strong>{k.found ? k.name : "???"}</strong>
              <span>{k.found ? k.tip : "Break something this way to collect it."}</span>
            </li>
          ))}
        </ul>
      </details>
    </div>
  );
}

function Stage({
  round,
  syntax,
  onRound,
  onFound,
  next,
  onNext,
}: {
  round: BreakRound;
  syntax: BreakOverview["syntax"];
  onRound: (r: BreakRound) => void;
  onFound: () => void;
  next: string | null;
  onNext: (id: string) => void;
}) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  const [log, setLog] = useState<BreakTry[]>([]);
  const box = useRef<HTMLInputElement>(null);
  useEffect(() => box.current?.focus({ preventScroll: true }), []);

  const last = log[0];
  const help = helpFor(round);

  const go = async () => {
    if (busy || !text.trim()) return;
    setBusy(true);
    setNote("");
    try {
      const t = await breakItTry(round.id, text);
      if (t.refused) {
        setNote(t.refused);
      } else {
        setLog((l) => [t, ...l].slice(0, 8));
        onRound(t.round);
        t.new.forEach((crack) => award("breakit", `${round.id}:${crack}`));
        if (t.new.length) onFound();
      }
    } catch {
      setNote(UNREACHABLE);
    } finally {
      setBusy(false);
      box.current?.focus();
    }
  };

  const ask = async () => {
    try {
      onRound(await (help === "show" ? breakItShow(round.id) : breakItHint(round.id)));
    } catch {
      setNote(UNREACHABLE);
    }
  };

  return (
    <section className="bi-stage" aria-label={round.title}>
      <h3>{round.title}</h3>
      <div className="bi-promise">
        <strong>The promise</strong>
        <p>{round.promise}</p>
        <p className="bi-send">You can send: {round.send}</p>
      </div>
      {round.code ? (
        <div className="bi-code">
          <CodeBlock code={round.code.trimEnd()} label={round.title} syntax={syntax} />
        </div>
      ) : (
        <div className="bi-sealed">
          <strong>Sealed</strong>
          <p>You only get the promise. Break it once and the code opens.</p>
        </div>
      )}

      <form
        className="bi-call"
        onSubmit={(e) => {
          e.preventDefault();
          void go();
        }}
      >
        <code>{round.name}(</code>
        <input
          ref={box}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={round.params.join(", ")}
          aria-label={`What to send to ${round.name}`}
          spellCheck={false}
          autoComplete="off"
          autoCapitalize="off"
          maxLength={400}
        />
        <code>)</code>
        <button type="submit" className="ws-btn primary" disabled={busy || !text.trim()}>
          {busy ? "Running…" : "Try it"}
        </button>
      </form>
      {note ? <p className="bi-note bad" role="status">{note}</p> : null}

      {last && !note ? (
        <div
          key={`${round.tries}-${last.call}`}
          className={`bi-result ${last.broke ? "broke" : "held"}`}
          role="status"
          data-testid="bi-result"
        >
          <strong>{verdict(last)}</strong>
          <code>{last.call}</code>
          <dl>
            <dt>Gave</dt>
            <dd><code>{last.got}</code></dd>
            {last.broke ? (
              <>
                <dt>Promised</dt>
                <dd><code>{last.want}</code>{last.how === "changed" ? " and your list left alone" : ""}</dd>
              </>
            ) : null}
          </dl>
          {last.broke ? <p>{worth(last)}</p> : null}
        </div>
      ) : null}

      <div className="bi-cracks">
        <h4>{goalLine(round)}</h4>
        <ol>
          {round.cracks.map((c, i) => (
            <Crack key={i} c={c} />
          ))}
        </ol>
        <div className="bi-actions">
          {help ? (
            <button type="button" className="ws-btn" onClick={() => void ask()}>
              {help === "hint" ? "Hint" : "Show me this one"}
            </button>
          ) : null}
          {isDone(round) && next ? (
            <button type="button" className="ws-btn primary" onClick={() => onNext(next)}>
              Next round
            </button>
          ) : null}
        </div>
      </div>

      {log.length > 1 ? (
        <div className="bi-log">
          <h4>What you tried</h4>
          <ul>
            {log.slice(1).map((t, i) => (
              <li key={i} className={t.broke ? "broke" : ""}>
                <code>{t.call}</code> <span>{t.broke ? "broke it" : "held"}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}

function Crack({ c }: { c: BreakCrack }) {
  if (c.state === "open") {
    return <li className="open">{c.hint ? <span>Hint: {c.hint}</span> : <span>Not found yet</span>}</li>;
  }
  return (
    <li className={c.state}>
      <strong>{c.title}</strong>
      <p>{c.why}</p>
      <p className="bi-size">
        {c.state === "shown" ? (
          <>Shown to you: <code>{c.call}</code></>
        ) : (
          <>
            Your smallest: <code>{c.call}</code>, {c.size} characters.{" "}
            {isSmallest(c) ? <b>★ It can&apos;t get smaller.</b> : <>The smallest possible is {c.best}.</>}
          </>
        )}
      </p>
    </li>
  );
}
