/**
 * The quest log: goal-shaped paths through the app's existing material (code_coach/quests).
 *
 * Quests down the left with a bar each; the chosen quest on the right - its goal, its chapters, and every objective
 * with its three checkmarks (QuestChecks.tsx: a check per third of a page, per good round or pass). The next objective is lit, with Go: Go points that mode at the item (lastKeys.aimQuest: a
 * session kind through aimAt, the same way Session's queue does) and opens its tab, switching the app's language first when the objective is in
 * another one. Done marks are read from what each mode records, so nothing here can drift from the real progress.
 * Rules in lib/quests.ts.
 */

import { useEffect, useRef, useState } from "react";

import {
  chapterState,
  countLine,
  goLabel,
  EDGE_TOP,
  edgeScrollStep,
  isCustomOrder,
  moveQuest,
  objectiveAt,
  orderQuests,
  percent,
  pickQuest,
  whereLine,
  type QuestLog as Log,
} from "../lib/quests";
import type { Mode } from "./ModeBar";
import { QuestChecks, useQuestGo } from "./QuestChecks";
import "../styles/quests.css";

const PICKED_KEY = "code-coach:quest-picked";
/** The player's own order of the quest list (ids, top first); missing = the server's order. */
const ORDER_KEY = "code-coach:quest-order";

function readOrder(): string[] | null {
  try {
    const raw = localStorage.getItem(ORDER_KEY);
    const got: unknown = raw ? JSON.parse(raw) : null;
    return Array.isArray(got) ? got.filter((x): x is string => typeof x === "string") : null;
  } catch {
    return null;
  }
}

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
  const { busy, start } = useQuestGo(go, log?.language, onLanguage);
  const [order, setOrder] = useState<string[] | null>(readOrder);
  /** The quest being dragged, and the place it would land (an index into the list as drawn). */
  const [dragging, setDragging] = useState<string | null>(null);
  const [dropAt, setDropAt] = useState<number | null>(null);

  const quests = log ? orderQuests(log.quests, order) : [];
  const shown = log ? pickQuest(quests, picked) : null;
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

  const saveOrder = (ids: string[] | null) => {
    setOrder(ids);
    try {
      if (ids) localStorage.setItem(ORDER_KEY, JSON.stringify(ids));
      else localStorage.removeItem(ORDER_KEY);
    } catch {
      /* kept for this visit only */
    }
  };
  /** Move the quest at `from` to `to` in the list as drawn. */
  const move = (from: number, to: number) => saveOrder(moveQuest(quests.map((q) => q.id), from, to));
  const endDrag = () => {
    setDragging(null);
    setDropAt(null);
  };

  // While a quest is dragged, scroll the list when the pointer nears its top or bottom edge - fast at the edge, and
  // faster the longer it is held there (edgeScrollStep). The browser's own drag scrolling was too slow for a long list.
  const listRef = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (!dragging) return;
    const scroller = scrollParent(listRef.current);
    let y: number | null = null;
    let edgeSince: number | null = null;
    let frame = 0;
    const onOver = (e: DragEvent) => {
      if (e.clientY || e.clientX) y = e.clientY; // the last dragover can report 0,0 as the drag ends
    };
    const tick = (now: number) => {
      frame = requestAnimationFrame(tick);
      if (y === null) return;
      const box = scroller === document.scrollingElement
        ? { top: 0, bottom: window.innerHeight }
        : scroller.getBoundingClientRect();
      const atEdge = Math.abs(edgeScrollStep(y, box.top, box.bottom)) >= EDGE_TOP;
      if (!atEdge) edgeSince = null;
      else if (edgeSince === null) edgeSince = now;
      const step = edgeScrollStep(y, box.top, box.bottom, atEdge && edgeSince !== null ? now - edgeSince : 0);
      if (step) scroller.scrollTop += step;
    };
    document.addEventListener("dragover", onOver, true);
    frame = requestAnimationFrame(tick);
    return () => {
      document.removeEventListener("dragover", onOver, true);
      cancelAnimationFrame(frame);
    };
  }, [dragging]);

  if (error) return <p className="ql-note bad">{error}</p>;
  if (!log) return <p className="ql-note">Opening the quest log…</p>;
  if (!quest) return <p className="ql-note">No quests yet.</p>;

  const next = objectiveAt(quest, quest.next);

  return (
    <div className="ql">
      <nav
        ref={listRef}
        className="ql-list"
        aria-label="Quests"
        onDragOver={(e) => {
          if (dragging) e.preventDefault();
        }}
        onDrop={(e) => {
          e.preventDefault();
          const from = quests.findIndex((q) => q.id === dragging);
          if (from >= 0 && dropAt !== null) move(from, dropAt > from ? dropAt - 1 : dropAt);
          endDrag();
        }}
      >
        <p className="ql-order-hint">
          Drag a quest to put your priorities first (or Alt+Up/Down).
          {isCustomOrder(quests.map((q) => q.id), log.quests.map((q) => q.id)) ? (
            <button type="button" className="ql-order-reset" onClick={() => saveOrder(null)}>
              Reset order
            </button>
          ) : null}
        </p>
        {quests.map((q, i) => (
          <button
            key={q.id}
            type="button"
            draggable
            className={`ql-quest${q.id === quest.id ? " on" : ""}${q.next === null ? " complete" : ""}${
              q.id === dragging ? " dragging" : ""
            }${dropAt === i && dragging && dragging !== q.id ? " drop-before" : ""}${
              dropAt === quests.length && i === quests.length - 1 && dragging && dragging !== q.id ? " drop-after" : ""
            }`}
            aria-current={q.id === quest.id ? "true" : undefined}
            aria-keyshortcuts="Alt+ArrowUp Alt+ArrowDown"
            onClick={() => choose(q.id)}
            onKeyDown={(e) => {
              if (!e.altKey || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
              e.preventDefault();
              const to = e.key === "ArrowUp" ? i - 1 : i + 1;
              if (to < 0 || to >= quests.length) return;
              move(i, to);
              // The button keeps its key, so React moves the same element: keep the focus on it.
              const el = e.currentTarget;
              requestAnimationFrame(() => el.focus());
            }}
            onDragStart={(e) => {
              setDragging(q.id);
              e.dataTransfer.effectAllowed = "move";
              e.dataTransfer.setData("text/plain", q.id);
            }}
            onDragOver={(e) => {
              if (!dragging) return;
              e.preventDefault();
              const box = e.currentTarget.getBoundingClientRect();
              setDropAt(e.clientY < box.top + box.height / 2 ? i : i + 1);
            }}
            onDragEnd={endDrag}
          >
            <span className="ql-quest-title">{q.title}</span>
            <span className="ql-bar" aria-hidden="true">
              <span style={{ width: `${percent(q.checks, q.max_checks)}%` }} />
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
                        <QuestChecks o={o} />
                        <span className="ql-obj-name">{o.name}</span>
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

/** The nearest ancestor that scrolls (the page itself when none does). */
function scrollParent(el: HTMLElement | null): HTMLElement {
  for (let node = el?.parentElement ?? null; node; node = node.parentElement) {
    const o = getComputedStyle(node).overflowY;
    if ((o === "auto" || o === "scroll") && node.scrollHeight > node.clientHeight) return node;
  }
  return (document.scrollingElement as HTMLElement | null) ?? document.documentElement;
}
