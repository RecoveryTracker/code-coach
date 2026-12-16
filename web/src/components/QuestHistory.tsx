/**
 * History (Session's second tab, 2026-12-16): only what you have played, grouped like the quest log - each quest's
 * chapters with the objectives you touched, then "Elsewhere" for everything no quest names - with its three
 * checkmarks, when you last played it (where the mode keeps a date), and Go, exactly as in Quests.
 * Built from GET /api/quests/history (code_coach/quests.history); rules in lib/quests.ts.
 */

import { useEffect, useState } from "react";

import { fetchQuestHistory } from "../api";
import { groupCount, lastLine, whereLine, goLabel, type QuestHistory as History } from "../lib/quests";
import type { Mode } from "./ModeBar";
import { QuestChecks, useQuestGo } from "./QuestChecks";
import "../styles/quests.css";

type Props = {
  go: (mode: Mode) => void;
  onLanguage?: (language: string) => Promise<void>;
};

function today(): string {
  const d = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

export default function QuestHistory({ go, onLanguage }: Props) {
  const [data, setData] = useState<History | null>(null);
  const [error, setError] = useState("");
  const { busy, start } = useQuestGo(go, data?.language, onLanguage);

  useEffect(() => {
    let alive = true;
    fetchQuestHistory()
      .then((h) => alive && setData(h))
      .catch((e: unknown) => alive && setError(e instanceof Error ? e.message : String(e)));
    return () => {
      alive = false;
    };
  }, []);

  if (error) return <p className="ql-note bad">{error}</p>;
  if (!data) return <p className="ql-note">Reading what you have done…</p>;
  if (!data.groups.length) {
    return <p className="ql-note">Nothing played yet. Pick a quest and press Go - it will show up here.</p>;
  }

  const now = today();
  return (
    <div className="qh">
      {data.groups.map((g) => (
        <section key={g.id || "elsewhere"} className="qh-group" aria-label={g.title}>
          <h3>
            {g.title} <span className="ql-quest-count">· {groupCount(g)} played</span>
          </h3>
          {g.chapters.map((ch) => (
            <div key={ch.name}>
              <p className="qh-chapter">{ch.name}</p>
              <ul className="ql-objectives qh-list">
                {ch.objectives.map((o) => (
                  <li key={`${o.kind}:${o.id}:${o.language}`} className={o.done ? "done" : ""}>
                    <QuestChecks o={o} />
                    <span className="ql-obj-name">{o.name}</span>
                    <span className="ql-where">{whereLine(o)}</span>
                    <span className="qh-last">{lastLine(o.last, now)}</span>
                    <button
                      type="button"
                      className="ql-go"
                      onClick={() => void start(o)}
                      disabled={busy}
                      title={goLabel(o, data.language)}
                    >
                      Go
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      ))}
    </div>
  );
}
