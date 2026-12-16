/**
 * Shared by the quest log and History: an objective's three checkmarks, and Go (switch language if needed, point
 * the mode at the item, open its tab). Rules in lib/quests.ts.
 */

import { useState } from "react";

import { aimQuest } from "../lastKeys";
import { checkMarks, checksLine, type QuestObjective } from "../lib/quests";
import type { Mode } from "./ModeBar";

export function QuestChecks({ o }: { o: QuestObjective }) {
  const line = checksLine(o);
  return (
    <span className="ql-checks" title={line}>
      {checkMarks(o.checks).map((on, i) => (
        <span key={i} className={`ql-check${on ? " on" : ""}`} aria-hidden="true">
          {on ? "✓" : "·"}
        </span>
      ))}
      <span className="ql-sr">{` (${line})`}</span>
    </span>
  );
}

/** Go for an objective: switches the app's language first when the objective is in another one. */
export function useQuestGo(
  go: (mode: Mode) => void,
  appLanguage: string | undefined,
  onLanguage?: (language: string) => Promise<void>,
) {
  const [busy, setBusy] = useState(false);
  const start = async (o: QuestObjective) => {
    if (busy) return;
    setBusy(true);
    try {
      if (o.language && o.language !== appLanguage && onLanguage) await onLanguage(o.language);
      const mode = aimQuest(o.kind, o.id);
      if (mode) go(mode);
    } finally {
      setBusy(false);
    }
  };
  return { busy, start };
}
