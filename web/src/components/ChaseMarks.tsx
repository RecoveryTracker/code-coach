/**
 * The three check marks you are chasing, wherever a tab shows something that earns them: grey until earned, then blue
 * (the user, 2026-12-23: "dangling the carrot in front of you"). The same checks the quest log counts; the pop-up when
 * one is earned is QuestToasts. The Workbook has its own row, with a mark after exercises 7, 14 and 20.
 */

import { useEffect, useRef } from "react";

import { chaseLine, checkMarks, checksGained } from "../lib/quests";
import { noticeOutsideQuests, useChecks } from "../lib/questWatch";
import "../styles/quests.css";

export function ChaseMarks({ checks, line }: { checks: number; line?: string }) {
  const words = line ?? chaseLine(checks);
  return (
    <span className="chase" role="img" aria-label={words} title={words}>
      {checkMarks(checks).map((on, i) => (
        <span key={i} className={`chase-mark${on ? " on" : ""}`} aria-hidden="true">✓</span>
      ))}
    </span>
  );
}

/**
 * For an item in a quiz tab, one check per pass. The quest log announces a check for anything a quest names; an item in
 * no quest is announced from here, so a mark never turns blue without the pop-up.
 */
export function ItemChase({ kind, id, name, where, checks, line }: {
  kind: string;
  id: string;
  name: string;
  where: string;
  checks: number;
  line?: string;
}) {
  const last = useRef({ id, checks });
  useEffect(() => {
    const before = last.current;
    last.current = { id, checks };
    if (before.id === id && checksGained(before.checks, checks)) noticeOutsideQuests(kind, id, name, where, checks);
  }, [kind, id, name, where, checks]);
  return <ChaseMarks checks={checks} line={line} />;
}

/** For a tab that does not know its own checks: they come from the quest log. Nothing until it has been read. */
export function QuestChase({ kind, id, language }: { kind: string; id: string; language: string }) {
  const checks = useChecks(kind, id, language);
  return checks === null ? null : <ChaseMarks checks={checks} line={chaseLine(checks, kind)} />;
}
