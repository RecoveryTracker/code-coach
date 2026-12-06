/**
 * The quest log: goal-shaped paths through the app's existing material (code_coach/quests).
 *
 * Quests down the left with a bar each; the chosen quest on the right - its goal, its chapters, and every objective
 * with a tick when done. The next objective is lit, with Go: Go points that mode at the item (lastKeys.aimQuest: a
 * session kind through aimAt, the same way Session's queue does) and opens its tab, switching the app's language first when the objective is in
 * another one. Done marks are read from what each mode records, so nothing here can drift from the real progress.
 * Rules in lib/quests.ts.
 */

import { useEffect, useState } from "react";

import { aimQuest } from "../lastKeys";
import {
  chapterState,
  countLine,
  goLabel,
  objectiveAt,
  percent,
  pickQuest,
  whereLine,
  type QuestLog as Log,
  type QuestObjective,
} from "../lib/quests";
import type { Mode } from "./ModeBar";
import "../styles/quests.css";

const PICKED_KEY = "code-coach:quest-picked";

type Props = {
  log: Log | null;
  error: string;
  go: (mode: Mode) => void;
  /** Switch the app's language (Workbook and Brain Drills objectives are in one). */
  onLanguage?: (language: string) => Promise<void>;
};

export default function QuestLog({ log, error, go, onLanguage }: Props) {
  const [picked, setPicked] = useState<string | null>(() => {
    try {
      return localStorage.getItem(PICKED_KEY);
    } catch {
      return null;
    }
  });
  const [openChapter, setOpenChapter] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const shown = log ? pickQuest(log.quests, picked) : null;
  const quest = log?.quests.find((q) => q.id === shown) ?? null;

  // A new quest opens on its current chapter.
  useEffect(() => {
    setOpenChapter(quest ? quest.current_chapter : null);
  }, [quest?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const choose = (id: string) => {
    setPicked(id);
    try {
      localStorage.setItem(PICKED_KEY, id);
    } catch {
      /* remembered for this visit only */
    }
  };

  const start = async (o: QuestObjective) => {
    if (busy || !log) return;
    setBusy(true);
    try {
      if (o.language && o.language !== log.language && onLanguage) await onLanguage(o.language);
      const mode = aimQuest(o.kind, o.id);
      if (mode) go(mode);
    } finally {
      setBusy(false);
    }
  };

  if (error) return <p className="ql-note bad">{error}</p>;
  if (!log) return <p className="ql-note">Opening the quest log…</p>;
  if (!quest) return <p className="ql-note">No quests yet.</p>;

  const next = objectiveAt(quest, quest.next);

  return (
    <div className="ql">
      <nav className="ql-list" aria-label="Quests">
        {log.quests.map((q) => (
          <button
            key={q.id}
            type="button"
            className={`ql-quest${q.id === quest.id ? " on" : ""}${q.next === null ? " complete" : ""}`}
            aria-current={q.id === quest.id ? "true" : undefined}
            onClick={() => choose(q.id)}
          >
            <span className="ql-quest-title">{q.title}</span>
            <span className="ql-bar" aria-hidden="true">
              <span style={{ width: `${percent(q.done, q.total)}%` }} />
            </span>
            <span className="ql-quest-count">{countLine(q.done, q.total)}</span>
          </button>
        ))}
      </nav>

      <section className="ql-detail" aria-label={quest.title}>
        <h3 className="ql-title">{quest.title}</h3>
        <p className="ql-goal">{quest.goal}</p>
        <p className="ql-blurb">{quest.blurb}</p>

        {next ? (
          <div className="ql-next" data-testid="ql-next">
            <span className="ql-next-label">Next objective</span>
            <span className="ql-next-name">{next.name}</span>
            <span className="ql-where">{whereLine(next)}</span>
            <button type="button" className="ws-btn primary" onClick={() => void start(next)} disabled={busy}>
              {goLabel(next, log.language)}
            </button>
          </div>
        ) : (
          <div className="ql-next done">
            <span className="ql-next-label">Quest complete</span>
            <span className="ql-next-name">{quest.after || "Every objective is done."}</span>
          </div>
        )}

        {quest.chapters.map((ch, ci) => {
          const state = chapterState(quest, ci);
          const open = openChapter === ci;
          return (
            <div key={ci} className={`ql-chapter ${state}`}>
              <button
                type="button"
                className="ql-chapter-head"
                aria-expanded={open}
                onClick={() => setOpenChapter(open ? null : ci)}
              >
                <span className="ql-chapter-mark" aria-hidden="true">
                  {state === "done" ? "✓" : state === "current" ? "▶" : "○"}
                </span>
                <span className="ql-chapter-name">{ch.name}</span>
                <span className="ql-chapter-count">{countLine(ch.done, ch.total)}</span>
              </button>
              {open ? (
                <div className="ql-chapter-body">
                  <p className="ql-chapter-blurb">{ch.blurb}</p>
                  <ul className="ql-objectives">
                    {ch.objectives.map((o) => (
                      <li
                        key={o.key}
                        className={`${o.done ? "done" : ""}${o.key === quest.next ? " next" : ""}`}
                      >
                        <span className="ql-tick" aria-hidden="true">{o.done ? "✓" : "·"}</span>
                        <span className="ql-obj-name">
                          {o.name}
                          <span className="ql-sr">{o.done ? " (done)" : ""}</span>
                        </span>
                        <span className="ql-where">{whereLine(o)}</span>
                        <button
                          type="button"
                          className="ql-go"
                          onClick={() => void start(o)}
                          disabled={busy}
                          title={goLabel(o, log.language)}
                        >
                          Go
                        </button>
                      </li>
                    ))}
                  </ul>
                  {ci === quest.chapters.length - 1 && quest.after ? (
                    <p className="ql-after">{quest.after}</p>
                  ) : null}
                </div>
              ) : null}
            </div>
          );
        })}
      </section>
    </div>
  );
}
