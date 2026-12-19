/**
 * Quest checks earned anywhere in the app (the user, 2026-12-19: "anywhere it earns you a check mark on the quests
 * view, it should say so"). Every success already reports through Momentum's `award`, and the two quest steps that pay
 * no XP (a Concepts card revealed, a Brain Drills retry cleared) call `pulse` themselves. A pulse re-reads the quest
 * log a moment later and compares it with the last reading (`checksEarned`, pure, in quests.ts); each objective whose
 * checks went up becomes a corner notice (QuestToasts.tsx). Like `award`, nothing here can throw into a mode.
 */

import { useSyncExternalStore } from "react";
import { checksEarned, type CheckEarned, type QuestLog } from "./quests";

export interface QuestNotice extends CheckEarned {
  id: number;
}

/** How long after a success to re-read: the mode's own save (a result post) may land just after its award. */
const SETTLE_MS = 700;
/** How long a notice stays. */
export const NOTICE_MS = 6000;
/** At most this many on screen; the oldest go first. */
const MAX_NOTICES = 3;

let baseline: QuestLog | null = null;
let notices: QuestNotice[] = [];
let counter = 0;
let timer: ReturnType<typeof setTimeout> | null = null;
let reading = false;
let again = false;
const listeners = new Set<() => void>();

function emit(): void {
  listeners.forEach((l) => l());
}

async function readLog(): Promise<QuestLog | null> {
  try {
    const res = await fetch("/api/quests");
    if (!res.ok) return null;
    return (await res.json()) as QuestLog;
  } catch {
    return null;
  }
}

async function compare(): Promise<void> {
  if (reading) {
    again = true;
    return;
  }
  reading = true;
  try {
    const now = await readLog();
    if (!now) return;
    if (baseline) {
      const fresh = checksEarned(baseline, now).map((c) => ({ ...c, id: ++counter }));
      if (fresh.length) {
        notices = [...notices, ...fresh].slice(-MAX_NOTICES);
        emit();
      }
    }
    baseline = now;
  } finally {
    reading = false;
    if (again) {
      again = false;
      void compare();
    }
  }
}

/** Take the first reading, so the first success has something to compare with. Called once when the app starts. */
export function startQuestWatch(): void {
  if (baseline || reading) return;
  void compare();
}

/** Something that may earn a check just happened: look again shortly (several pulses close together read once). */
export function pulse(): void {
  try {
    if (timer) clearTimeout(timer);
    timer = setTimeout(() => {
      timer = null;
      void compare();
    }, SETTLE_MS);
  } catch {
    /* a notice is never worth breaking a screen */
  }
}

export function dismissNotice(id: number): void {
  const left = notices.filter((n) => n.id !== id);
  if (left.length !== notices.length) {
    notices = left;
    emit();
  }
}

function subscribe(l: () => void): () => void {
  listeners.add(l);
  return () => {
    listeners.delete(l);
  };
}

function snapshot(): QuestNotice[] {
  return notices;
}

export function useQuestNotices(): QuestNotice[] {
  return useSyncExternalStore(subscribe, snapshot, snapshot);
}
