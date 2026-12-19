/**
 * "Check 2 of 3 earned": a corner notice whenever a success anywhere in the app earns a quest check (rules in
 * lib/quests.ts `checksEarned`, timing in lib/questWatch.ts). Bottom right, so it never covers Momentum's toasts
 * (bottom centre); each goes after a few seconds or on a click. The three marks show where the objective now stands.
 */

import { useEffect } from "react";
import { checkMarks } from "../lib/quests";
import { NOTICE_MS, dismissNotice, startQuestWatch, useQuestNotices, type QuestNotice } from "../lib/questWatch";
import "../styles/quests.css";

function Notice({ n }: { n: QuestNotice }) {
  useEffect(() => {
    const t = setTimeout(() => dismissNotice(n.id), NOTICE_MS);
    return () => clearTimeout(t);
  }, [n.id]);
  return (
    <button type="button" className="qt-notice" onClick={() => dismissNotice(n.id)} title="Dismiss">
      <span className="qt-marks" aria-hidden="true">
        {checkMarks(n.checks).map((on, i) => (
          <span key={i} className={`qt-mark${on ? " on" : ""}`}>
            {on ? "✓" : "·"}
          </span>
        ))}
      </span>
      <span className="qt-text">
        <strong className="qt-title">{n.title}</strong>
        <span className="qt-what">{n.what}</span>
        <span className="qt-detail">{n.detail}</span>
      </span>
    </button>
  );
}

export function QuestToasts() {
  const notices = useQuestNotices();
  useEffect(() => {
    startQuestWatch();
  }, []);
  return (
    <div className="qt-stack" role="status" aria-live="polite">
      {notices.map((n) => (
        <Notice key={n.id} n={n} />
      ))}
    </div>
  );
}
