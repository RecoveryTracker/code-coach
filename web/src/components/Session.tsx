/**
 * One queue across every practice, so the session starts with practice
 * rather than with deciding what to practise.
 *
 * There are eleven screens. Each already knows which of its own items has
 * had fewest goes and longest ago, which is right and does not answer the
 * question you actually have when you sit down. Answering it eleven times
 * by hand is a cost paid before anything is learned.
 *
 * Clicking an item points that mode at it and opens the mode. It does that
 * by writing the same "last item" key the mode already reads when it starts
 * — so arriving from the queue takes the identical code path as coming back
 * to what you were doing yesterday, and there is no second way in to keep
 * working.
 *
 * The ticks are this screen's own memory of the visit, not a claim about
 * whether you got it right. The mode records that, and the queue is rebuilt
 * from the real counts whenever you come back — so something you opened and
 * did not finish is still cold, and will be offered again. A tick that
 * claimed more than that would be the only dishonest number in the app.
 *
 * Quests (the first tab, 2026-12-06): the user never got on with the queue and pictured a quest log instead - a goal
 * such as "Bug bounty hunter" cut into chapters of hand-picked objectives from every mode (QuestLog.tsx,
 * code_coach/quests). Queue and History are still one click away.
 *
 * 2026-12-16: the user said Quests had taken over the queue ("a better version of what queue was"), so the Session
 * tab shows only Quests and History. History is now QuestHistory.tsx: what you played, grouped like the quest log.
 * The queue below is HIDDEN, not deleted (no tab leads to it; a saved "queue" view opens Quests) - bring it back by
 * adding "queue" to SHOWN, but it would need reworking first. SessionHistory.tsx (the old counts view) is unused.
 */

import { useCallback, useEffect, useState } from "react";

import { fetchQuests, fetchSession } from "../api";
import QuestLog from "./QuestLog";
import type { QuestLog as QuestLogData } from "../lib/quests";
import QuestHistory from "./QuestHistory";
import { aimAt } from "../lastKeys";
import type { Practice } from "../lastKeys";
import type { Mode } from "./ModeBar";
import type { SessionItem, SessionQueue } from "../types";

/** How many to line up. Twenty is about half an hour of short items. */
const SIZE_KEY = "code-coach:session-size";
const SIZES = [10, 20, 30];

/** Which tab was showing: quests, queue or history. (A new key, so everyone meets the quest log first once.) */
const VIEW_KEY = "code-coach:session-tab";
type View = "quests" | "queue" | "history";
/** The tabs on screen. The queue is hidden for now (see the note at the top). */
const SHOWN: readonly View[] = ["quests", "history"];

/** Which ones have been opened this visit. */
const VISITED_KEY = "code-coach:session-visited";

function readVisited(): string[] {
  try {
    const raw = localStorage.getItem(VISITED_KEY);
    return raw ? (JSON.parse(raw) as string[]) : [];
  } catch {
    return [];
  }
}

function writeVisited(ids: string[]): void {
  try {
    localStorage.setItem(VISITED_KEY, JSON.stringify(ids));
  } catch {
    /* a blocked store costs the ticks and nothing else */
  }
}

type Props = {
  go: (mode: Mode) => void;
  /** Switch the app's language first (a quest objective in Workbook or Brain Drills names one). */
  onLanguage?: (language: string) => Promise<void>;
};

export default function Session({ go, onLanguage }: Props) {
  const [queue, setQueue] = useState<SessionQueue | null>(null);
  const [size, setSize] = useState(() => {
    try {
      const saved = Number(localStorage.getItem(SIZE_KEY));
      return SIZES.includes(saved) ? saved : 20;
    } catch {
      return 20;
    }
  });
  const [visited, setVisited] = useState<string[]>(readVisited);
  /* Queue is what next; History is what has been done and what is due. */
  const [view, setView] = useState<View>(() => {
    try {
      const saved = localStorage.getItem(VIEW_KEY) as View | null;
      return saved && SHOWN.includes(saved) ? saved : "quests";
    } catch {
      return "quests";
    }
  });
  const [error, setError] = useState("");
  const [quests, setQuests] = useState<QuestLogData | null>(null);
  const [questError, setQuestError] = useState("");

  useEffect(() => {
    if (view !== "quests") return;
    let alive = true;
    fetchQuests()
      .then((data) => alive && setQuests(data))
      .catch((e: unknown) => alive && setQuestError(e instanceof Error ? e.message : String(e)));
    return () => {
      alive = false;
    };
  }, [view]);

  useEffect(() => {
    if (view !== "queue") return;
    let alive = true;
    fetchSession(size)
      .then((data) => alive && setQueue(data))
      .catch((e: unknown) =>
        setError(e instanceof Error ? e.message : String(e)),
      );
    return () => {
      alive = false;
    };
  }, [size, view]);

  const open = useCallback(
    (item: SessionItem) => {
      const key = `${item.practice}:${item.id}`;
      const next = visited.includes(key) ? visited : [...visited, key];
      setVisited(next);
      writeVisited(next);
      go(aimAt(item.practice as Practice, item.id));
    },
    [go, visited],
  );

  const startOver = useCallback(() => {
    setVisited([]);
    writeVisited([]);
    fetchSession(size)
      .then(setQueue)
      .catch((e: unknown) =>
        setError(e instanceof Error ? e.message : String(e)),
      );
  }, [size]);

  const pickSize = (n: number) => {
    setSize(n);
    try {
      localStorage.setItem(SIZE_KEY, String(n));
    } catch {
      /* same */
    }
  };

  const pickView = (next: View) => {
    setView(next);
    try {
      localStorage.setItem(VIEW_KEY, next);
    } catch {
      /* same */
    }
  };

  /* One heading, "Quests", with a History switch on the same line (the user's design, 2026-12-17): on shows what
     you have played, off goes back to the quest log. The queue has no way in for now (see the note at the top). */
  if (view !== "queue") {
    const history = view === "history";
    return (
      <div className="session-wrap">
        <header className="session-head">
          <div>
            <div className="quests-title">
              <h2>Quests</h2>
              <button
                type="button"
                className={`ws-btn${history ? " primary on" : ""}`}
                aria-pressed={history}
                title={history ? "Back to the quest log" : "Everything you have played"}
                onClick={() => pickView(history ? "quests" : "history")}
              >
                History
              </button>
            </div>
            <p className="lessons-intro">
              {history
                ? "Everything you have played, grouped like the quest log, with its checks and when you last played " +
                  "it. Go opens it again."
                : "Goals made of pieces from every mode. Pick a quest, then follow its next objective. Each objective " +
                  "has three checks: a third of a page solved, a quiz passed, or a Brain Drills round with its misses " +
                  "fixed earns one. Playing an item anywhere counts here too."}
            </p>
          </div>
        </header>
        {history ? (
          <QuestHistory go={go} onLanguage={onLanguage} />
        ) : (
          <QuestLog log={quests} error={questError} go={go} onLanguage={onLanguage} />
        )}
      </div>
    );
  }

  if (error && !queue) {
    return <div className="lessons-empty">Could not build a queue: {error}</div>;
  }
  if (!queue) return <div className="lessons-empty">Loading…</div>;

  const done = queue.items.filter((i) =>
    visited.includes(`${i.practice}:${i.id}`),
  ).length;
  const next = queue.items.find(
    (i) => !visited.includes(`${i.practice}:${i.id}`),
  );

  return (
    <div className="session-wrap">
      <header className="session-head">
        <div>
          <h2>Session</h2>
          <p className="lessons-intro">
            The coldest thing from each practice, dealt round the table.
            Whatever you have done least, and of those the longest ago.
          </p>
        </div>
        <div className="session-controls">
          <button type="button" className="ws-btn" onClick={() => pickView("quests")}>
            Quests
          </button>
          <span className="session-count">
            {done} of {queue.items.length} opened
          </span>
          <div className="session-sizes">
            {SIZES.map((n) => (
              <button
                key={n}
                type="button"
                className={`ws-btn${n === size ? " on" : ""}`}
                onClick={() => pickSize(n)}
              >
                {n}
              </button>
            ))}
          </div>
          {next ? (
            <button
              type="button"
              className="ws-btn primary"
              onClick={() => open(next)}
            >
              {done ? "Next" : "Start"}: {next.name}
            </button>
          ) : (
            <button type="button" className="ws-btn" onClick={startOver}>
              Build a new queue
            </button>
          )}
        </div>
      </header>

      <ol className="session-list">
        {queue.items.map((item, i) => {
          const key = `${item.practice}:${item.id}`;
          const seen = visited.includes(key);
          const isNext = next ? key === `${next.practice}:${next.id}` : false;
          return (
            <li key={key}>
              <button
                type="button"
                className={
                  "session-item"
                  + (seen ? " seen" : "")
                  + (isNext ? " next" : "")
                }
                onClick={() => open(item)}
              >
                <span className="session-num">{i + 1}</span>
                <span className="session-where">{item.label}</span>
                <span className="session-name">{item.name}</span>
                <span className="session-goes">
                  {item.done
                    ? `done ${item.done}×`
                    : "not tried"}
                </span>
                {seen ? (
                  <span className="session-tick" title="Opened this session">
                    opened
                  </span>
                ) : null}
              </button>
            </li>
          );
        })}
      </ol>

      <p className="session-note">
        {/* Said out loud, because a tick that looked like a score would be
            the only number here that was not earned. */}
        Opened is this screen remembering the visit, not a mark. Whether it
        counted is recorded by the practice itself, and the queue is rebuilt
        from those counts each time you come back — so anything you opened
        and did not finish is still cold, and will come round again.
      </p>
    </div>
  );
}
