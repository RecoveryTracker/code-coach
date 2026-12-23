/**
 * Concepts: the interview questions that are not coding problems - from "What is a JSON file?" to page faults,
 * plus each language's latest version, its history, and computer science culture.
 *
 * Answers are hidden until you ask for them, because reading a question and its answer together teaches you that
 * you knew it. The point is to try to say it first and then find out. The default view deals one card at a time
 * (Show answer, then "I had it" or "Not yet", then the next); the List view shows a whole topic at once.
 *
 * What you revealed, knew and want again is saved (`/api/concepts/progress`, concepts.json), so the topic list can
 * show how far you are and a quest can tick a topic once every question in it has been seen. Rules: lib/concepts.ts.
 */

import { useCallback, useEffect, useMemo, useState } from "react";
import { fetchConceptProgress, fetchConcepts, markConcept } from "../api";
import {
  applyMark,
  cardKey,
  counts,
  dealt,
  grouped,
  positionLine,
  shuffled,
  type ConceptMarks,
  type Filter,
} from "../lib/concepts";
import { takeAim } from "../lastKeys";
import { award } from "../lib/momentum";
import { checksAt, toGoLine } from "../lib/quests";
import type { ConceptTopic } from "../types";
import { ChaseMarks } from "./ChaseMarks";

type Props = {
  /** Which language's topics to show. Changing it refetches. */
  language: string;
};

const EMPTY: ConceptMarks = { seen: [], had: [], again: [] };
const VIEW_KEY = "code-coach:concepts-view";

function savedView(): "cards" | "list" {
  try {
    return localStorage.getItem(VIEW_KEY) === "list" ? "list" : "cards";
  } catch {
    return "cards";
  }
}

export default function Concepts({ language }: Props) {
  const [topics, setTopics] = useState<ConceptTopic[]>([]);
  const [openTopic, setOpenTopic] = useState<string | null>(null);
  const [marks, setMarks] = useState<ConceptMarks>(EMPTY);
  const [view, setView] = useState<"cards" | "list">(savedView);
  const [filter, setFilter] = useState<Filter>("all");
  const [shuffle, setShuffle] = useState(false);
  const [run, setRun] = useState(0);
  const [order, setOrder] = useState<number[]>([]);
  const [at, setAt] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const [shown, setShown] = useState<Set<string>>(new Set());
  const [error, setError] = useState<string | null>(null);

  // Most of the bank is the same whatever you write, but the topic on the language's own semantics follows the
  // picker, so this refetches rather than loading once.
  useEffect(() => {
    let cancelled = false;
    void (async () => {
      try {
        const [got, progress] = await Promise.all([fetchConcepts(language), fetchConceptProgress()]);
        if (cancelled) return;
        setTopics(got);
        setMarks(progress);
        // A quest's Go names a topic (one-shot); else keep the one you were reading, else the first.
        const aimed = takeAim("concepts");
        if (aimed && got.some((t) => t.id === aimed)) {
          setOpenTopic(aimed);
          setView("cards");
          setFilter("all");
        } else {
          setOpenTopic((id) => (id && got.some((t) => t.id === id) ? id : (got[0]?.id ?? null)));
        }
      } catch {
        if (!cancelled) setError("Couldn't load the concept questions.");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [language]);

  const open = topics.find((t) => t.id === openTopic) ?? null;

  // A run is dealt when the topic, filter or shuffle changes (or Start again) - NOT when a mark changes, or the
  // "not seen yet" run would shrink under you as you go.
  useEffect(() => {
    if (!open) return;
    const picked = dealt(open, marks, filter);
    setOrder(shuffle ? shuffled(picked, Math.random) : picked);
    setAt(0);
    setRevealed(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open?.id, filter, shuffle, run]);

  useEffect(() => {
    try {
      localStorage.setItem(VIEW_KEY, view);
    } catch {
      /* not remembered */
    }
  }, [view]);

  const mark = useCallback((key: string, verdict: "seen" | "had" | "again") => {
    setMarks((m) => applyMark(m, key, verdict));
    void markConcept(key, verdict)
      .then(setMarks)
      .catch(() => {
        /* kept on screen; saved next time */
      });
    if (verdict === "had") award("concept", key);
  }, []);

  const question = open && at < order.length ? open.questions[order[at]] : null;

  const reveal = useCallback(() => {
    if (!question || revealed) return;
    setRevealed(true);
    mark(question.key, "seen");
  }, [question, revealed, mark]);

  const next = useCallback(() => {
    setAt((i) => Math.min(i + 1, order.length));
    setRevealed(false);
  }, [order.length]);

  const back = useCallback(() => {
    setAt((i) => Math.max(0, i - 1));
    setRevealed(false);
  }, []);

  const judge = useCallback(
    (verdict: "had" | "again") => {
      if (!question || !revealed) return;
      mark(question.key, verdict);
      next();
    },
    [question, revealed, mark, next],
  );

  useEffect(() => {
    if (view !== "cards") return;
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement | null;
      const typing = !!el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
      // A focused button already answers Enter and Space with a click; leave those to it.
      const onButton = !!el && el.tagName === "BUTTON" && (e.key === "Enter" || e.key === " ");
      const action = cardKey(e.key, revealed, { typing: typing || onButton, modifier: e.ctrlKey || e.metaKey || e.altKey });
      if (!action) return;
      e.preventDefault();
      if (action === "reveal") reveal();
      else if (action === "had" || action === "again") judge(action);
      else if (action === "next") next();
      else if (action === "back") back();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [view, revealed, reveal, judge, next, back]);

  const groups = useMemo(() => grouped(topics), [topics]);

  if (error) {
    // Not lessons-wrap: that is the two-column grid, and an error squeezed into the topic column is its own bug.
    return <div className="lessons-empty">{error}</div>;
  }

  const total = topics.reduce((sum, t) => sum + t.questions.length, 0);
  const openCounts = open ? counts(open, marks) : null;
  const markOf = (key: string) =>
    marks.had.includes(key) ? "had" : marks.again.includes(key) ? "again" : marks.seen.includes(key) ? "seen" : "";

  return (
    <div className="lessons-wrap">
      <nav className="lessons-list">
        <h2>Concepts</h2>
        <p className="lessons-intro">
          {total} interview questions that are not coding problems, plus versions, history and culture. Try to
          answer out loud first.
        </p>
        {groups.map((g) => (
          <section key={g.group} className="concept-group">
            <h3 className="concept-group-name">{g.group}</h3>
            {g.topics.map((topic) => {
              const c = counts(topic, marks);
              return (
                <button
                  key={topic.id}
                  type="button"
                  className={`lessons-pick${topic.id === openTopic ? " on" : ""}`}
                  onClick={() => setOpenTopic(topic.id)}
                >
                  <span className="lessons-pick-name">{topic.name}</span>
                  <span className="lessons-pick-blurb">
                    {c.seen === c.total ? `All ${c.total} seen` : `${c.seen} of ${c.total} seen`}
                    {c.again ? ` · ${c.again} not yet` : ""}{" "}
                    <ChaseMarks checks={checksAt(c.seen, c.total)} line={toGoLine(c.seen, c.total)} />
                  </span>
                  <span className="concept-bar" aria-hidden="true">
                    <span style={{ width: `${c.total ? Math.round((c.seen * 100) / c.total) : 0}%` }} />
                  </span>
                </button>
              );
            })}
          </section>
        ))}
      </nav>

      {open ? (
        <article className="lessons-open" data-testid="concept-open">
          <header>
            <h3>
              {open.name}
              {openCounts ? (
                <>
                  <ChaseMarks checks={checksAt(openCounts.seen, openCounts.total)} />
                  <span className="chase-line">{toGoLine(openCounts.seen, openCounts.total)}</span>
                </>
              ) : null}
            </h3>
            <p className="lessons-blurb">{open.blurb}</p>
            <div className="concept-controls">
              <div className="concept-seg" role="group" aria-label="View">
                <button type="button" className={`ws-btn${view === "cards" ? " on" : ""}`} onClick={() => setView("cards")}>
                  One at a time
                </button>
                <button type="button" className={`ws-btn${view === "list" ? " on" : ""}`} onClick={() => setView("list")}>
                  List
                </button>
              </div>
              {view === "cards" ? (
                <>
                  <div className="concept-seg" role="group" aria-label="Which questions">
                    {(
                      [
                        ["all", "All"],
                        ["unseen", "Not seen yet"],
                        ["again", `Not yet (${openCounts?.again ?? 0})`],
                      ] as [Filter, string][]
                    ).map(([f, label]) => (
                      <button
                        key={f}
                        type="button"
                        className={`ws-btn${filter === f ? " on" : ""}`}
                        onClick={() => setFilter(f)}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                  <label className="concept-shuffle">
                    <input type="checkbox" checked={shuffle} onChange={(e) => setShuffle(e.target.checked)} /> Shuffle
                  </label>
                </>
              ) : (
                <>
                  <button
                    type="button"
                    className="ws-btn"
                    onClick={() => {
                      setShown((was) => new Set([...was, ...open.questions.map((q) => q.key)]));
                      open.questions.forEach((q) => mark(q.key, "seen"));
                    }}
                  >
                    Show all answers
                  </button>
                  <button
                    type="button"
                    className="ws-btn"
                    onClick={() =>
                      setShown((was) => {
                        const nextShown = new Set(was);
                        open.questions.forEach((q) => nextShown.delete(q.key));
                        return nextShown;
                      })
                    }
                  >
                    Hide all
                  </button>
                </>
              )}
            </div>
          </header>

          {view === "cards" ? (
            <div className="concept-card-wrap">
              <p className="concept-pos" data-testid="concept-pos">
                {positionLine(Math.min(at, Math.max(order.length - 1, 0)), order.length, filter)}
              </p>
              {question ? (
                <div className="concept-card" data-testid="concept-card">
                  <p className="concept-card-ask">{question.ask}</p>
                  {revealed ? (
                    <>
                      <div className="concept-answer">
                        <p>{question.answer}</p>
                        {question.follow_up ? (
                          <p className="concept-follow">
                            <span className="concept-follow-tag">Then:</span> {question.follow_up}
                          </p>
                        ) : null}
                      </div>
                      <div className="concept-card-actions">
                        <button type="button" className="ws-btn primary" onClick={() => judge("had")}>
                          I had it <kbd>K</kbd>
                        </button>
                        <button type="button" className="ws-btn" onClick={() => judge("again")}>
                          Not yet <kbd>J</kbd>
                        </button>
                        <button type="button" className="ws-btn" onClick={next}>
                          Next <kbd>→</kbd>
                        </button>
                      </div>
                    </>
                  ) : (
                    <div className="concept-card-actions">
                      <button type="button" className="ws-btn primary" onClick={reveal} autoFocus>
                        Show answer <kbd>Space</kbd>
                      </button>
                      {at > 0 ? (
                        <button type="button" className="ws-btn" onClick={back}>
                          Back <kbd>←</kbd>
                        </button>
                      ) : null}
                    </div>
                  )}
                </div>
              ) : (
                <div className="concept-card concept-card-end" data-testid="concept-end">
                  {order.length ? (
                    <p>
                      That was all {order.length}. In this topic you had {openCounts?.had ?? 0} of{" "}
                      {openCounts?.total ?? 0}
                      {openCounts?.again ? `, and ${openCounts.again} are marked Not yet` : ""}.
                    </p>
                  ) : (
                    <p>{positionLine(0, 0, filter)}.</p>
                  )}
                  <div className="concept-card-actions">
                    {openCounts?.again && filter !== "again" ? (
                      <button type="button" className="ws-btn primary" onClick={() => setFilter("again")}>
                        Go over the {openCounts.again} marked Not yet
                      </button>
                    ) : null}
                    <button type="button" className="ws-btn" onClick={() => setRun((r) => r + 1)}>
                      Start again
                    </button>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <ol className="concept-list">
              {open.questions.map((q) => {
                const isShown = shown.has(q.key);
                const m = markOf(q.key);
                return (
                  <li className="concept-item" key={q.key}>
                    <button
                      type="button"
                      className="concept-ask"
                      onClick={() => {
                        setShown((was) => {
                          const nextShown = new Set(was);
                          if (nextShown.has(q.key)) nextShown.delete(q.key);
                          else nextShown.add(q.key);
                          return nextShown;
                        });
                        if (!isShown) mark(q.key, "seen");
                      }}
                      aria-expanded={isShown}
                    >
                      {q.ask}
                      {m === "had" ? <span className="concept-mark had"> ✓ had it</span> : null}
                      {m === "again" ? <span className="concept-mark again"> · not yet</span> : null}
                    </button>
                    {isShown ? (
                      <div className="concept-answer">
                        <p>{q.answer}</p>
                        {q.follow_up ? (
                          <p className="concept-follow">
                            <span className="concept-follow-tag">Then:</span> {q.follow_up}
                          </p>
                        ) : null}
                        <div className="concept-card-actions">
                          <button type="button" className="ws-btn" disabled={m === "had"} onClick={() => mark(q.key, "had")}>
                            {m === "had" ? "Had it" : "I had it"}
                          </button>
                          <button type="button" className="ws-btn" disabled={m === "again"} onClick={() => mark(q.key, "again")}>
                            Not yet
                          </button>
                        </div>
                      </div>
                    ) : (
                      <p className="concept-hint">Answer it, then click to check.</p>
                    )}
                  </li>
                );
              })}
            </ol>
          )}
        </article>
      ) : null}
    </div>
  );
}
