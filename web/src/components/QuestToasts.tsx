/**
 * "Check 2 of 3 earned": a pop-up whenever a success anywhere in the app earns a quest check (rules in
 * lib/quests.ts `checksEarned`, timing in lib/questWatch.ts). Top centre, so it is seen and never covers Momentum's toasts
 * (bottom centre); it takes no focus, so typing carries on, and each goes after a few seconds or on a click. The three marks show where the objective now stands.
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
      <span className="qt-stamp" aria-hidden="true">✓</span>
      <span className="qt-text">
        <strong className="qt-title">{n.title}</strong>
        <span className="qt-marks" aria-hidden="true">
          {checkMarks(n.checks).map((on, i) => (
            <span key={i} className={`chase-mark${on ? " on" : ""}`}>✓</span>
          ))}
        </span>
        <span className="qt-what">{n.what}</span>
        {n.detail ? <span className="qt-detail">{n.detail}</span> : null}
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
