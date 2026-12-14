import type { ReactNode } from "react";
import type { PracticeSession } from "../types";

export type CurriculumClass = {
  id: string;
  number?: number;
  name: string;
  description: string;
  lessons: {
    number: number;
    id: string;
    title: string;
    role: string;
    full_title: string;
  }[];
};

// Non-color status cue: color alone isn't enough (colorblind readers). A glyph
// carries the same good/bad/working meaning without relying on red vs green.
const STATUS_GLYPH: Record<string, string> = {
  good: "✓",
  bad: "✕",
  mid: "…",
  idle: "•",
};

/** Strip the redundant tail from "Type-along (endless)" etc. */
function lessonLabel(title: string): string {
  return title.replace(/\s*\(endless\)\s*$/i, "").trim();
}

type Props = {
  session: PracticeSession;
  curriculum: CurriculumClass[];
  exerciseIndex: number;
  exerciseTotal: number;
  statusText: string;
  statusClass: string;
  /** Check passed — light up Continue next to the status. */
  exerciseDone: boolean;
  onContinue: () => void;
  watching: boolean;
  chatOpen: boolean;
  onToggleChat: () => void;
  explainOpen: boolean;
  onToggleExplain: () => void;
  vizOpen: boolean;
  onToggleViz: () => void;
  onClassDelta: (d: number) => void;
  onLessonDelta: (d: number) => void;
  onExerciseDelta: (d: number) => void;
  onSelectClass: (id: string) => void;
  onSelectLesson: (n: number) => void;
  /** App title, centred on this line. */
  brand: ReactNode;
  /** Save / Load / Progress / Free mode / Start over / Run, right-aligned. */
  toolbar: ReactNode;
};

/**
 * Where am I, and how do I move?
 *
 * Class › Lesson › Exercise is a hierarchy, so it reads as one breadcrumb path
 * rather than three identical steppers competing for the same glance. Movement
 * is a single ‹ › pair that walks the curriculum in order — it rolls into the
 * next lesson (and class) at the end of one — so there's exactly one "forward".
 * Jumping anywhere is the dropdowns' job.
 */
export function CurriculumNav({
  session,
  curriculum,
  exerciseIndex,
  exerciseTotal,
  statusText,
  statusClass,
  exerciseDone,
  onContinue,
  watching,
  chatOpen,
  onToggleChat,
  explainOpen,
  onToggleExplain,
  vizOpen,
  onToggleViz,
  onClassDelta,
  onLessonDelta,
  onExerciseDelta,
  onSelectClass,
  onSelectLesson,
  brand,
  toolbar,
}: Props) {
  const classId = session.class_id ?? "foundations";
  const lessonNum = session.lesson_number ?? 1;
  const cls = curriculum.find((c) => c.id === classId) ?? curriculum[0] ?? null;
  const lessons = cls?.lessons ?? [];
  const totalEx = Math.max(1, exerciseTotal);
  const endless = Boolean(session.endless);
  const exDisplay = Math.min(exerciseIndex + 1, totalEx);
  const linesDone = session.lines_done ?? 0;
  const classTotal = session.class_total ?? 0;
  // 1-based, and clamped so the last line of a class reads as N of N rather
  // than wrapping to 0 the moment you finish it.
  const classPos = classTotal
    ? Math.min((session.class_position ?? 0) + exerciseIndex + 1, classTotal)
    : 0;

  // 17 classes in one flat list is a wall. Split the two things they actually
  // are: language fundamentals, and the LeetCode pattern set.
  const fundamentals = curriculum.filter((c) => !c.id.startsWith("lc-"));
  const leetcode = curriculum.filter((c) => c.id.startsWith("lc-"));

  // For the "Python only" tooltips on the tools that can't run here.
  const LANGUAGE_NAMES: Record<string, string> = {
    python: "Python",
    dart: "Dart",
    javascript: "JavaScript",
    typescript: "TypeScript",
    sql: "SQL",
    c: "C",
    cpp: "C++",
    rust: "Rust",
  };
  const languageName =
    LANGUAGE_NAMES[session.language ?? "python"] ?? session.language ?? "this language";

  return (
    <div className="cur-nav" aria-label="Curriculum navigation">
      {/* Coach tools + the Not yet / Got it status. */}
      <div className="cur-nav-line">
        {/* Shown even where it can't work, so the feature stays discoverable —
            but disabled, with the reason on hover. Python-only: it reads the
            code with Python's own parser. */}
        <button
          type="button"
          className={`coach-chat-toggle${explainOpen ? " active" : ""}`}
          onClick={onToggleExplain}
          disabled={session.can_explain === false}
          title={
            session.can_explain === false
              ? `Python only — it reads your code with Python's own parser, ` +
                `and there's no reader for ${languageName} yet.`
              : "The coach walks through your code line by line and explains the output"
          }
        >
          {explainOpen ? "Hide explain" : "Explain my code"}
        </button>

        <button
          type="button"
          className={`coach-chat-toggle${vizOpen ? " active" : ""}`}
          onClick={onToggleViz}
          disabled={session.can_visualize === false}
          title={
            session.can_visualize === false
              ? `Python only — it steps through the program as it runs, and ` +
                `there's no tracer for ${languageName} yet.`
              : "Step through your code and watch the arrays, pointers and nodes change"
          }
        >
          {vizOpen ? "Hide picture" : "Watch it run"}
        </button>

        <button type="button" className="coach-chat-toggle" onClick={onToggleChat}>
          {chatOpen ? "Hide chat" : "Ask coach"}
        </button>

        <div className={`cur-nav-status ${statusClass}`} title={statusText}>
          <span className="cur-nav-status-glyph" aria-hidden>
            {STATUS_GLYPH[statusClass] ?? "•"}
          </span>
          <span className="cur-nav-status-text">{statusText}</span>
          {watching ? <span className="live-pulse">…</span> : null}
          {exerciseDone ? (
            <button type="button" className="cur-nav-continue" onClick={onContinue}>
              Continue →
            </button>
          ) : null}
        </div>

        {brand}
        {toolbar}
      </div>

      {/* The path: Class › Lesson › Exercise, then one prev/next pair. */}
      <div className="cur-nav-line cur-nav-path-line">
        <nav className="cur-path" aria-label="Where you are">
          <span className="cur-crumb">
            <button
              type="button"
              className="cur-crumb-arrow"
              onClick={() => onClassDelta(-1)}
              aria-label="Previous class"
              title="Previous class"
            >
              ‹
            </button>
            <select
              className="cur-crumb-select"
              value={classId}
              onChange={(e) => onSelectClass(e.target.value)}
              aria-label="Choose class"
            >
              <optgroup label="Fundamentals">
                {fundamentals.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </optgroup>
              <optgroup label="Interview patterns">
                {leetcode.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name.replace(/^Problems\s*[—-]\s*/, "")}
                  </option>
                ))}
              </optgroup>
            </select>
            <button
              type="button"
              className="cur-crumb-arrow"
              onClick={() => onClassDelta(1)}
              aria-label="Next class"
              title="Next class"
            >
              ›
            </button>
          </span>

          <span className="cur-crumb">
            <button
              type="button"
              className="cur-crumb-arrow"
              onClick={() => onLessonDelta(-1)}
              aria-label="Previous lesson"
              title="Previous lesson — rolls into the class before it"
            >
              ‹
            </button>
            <select
              className="cur-crumb-select"
              value={lessonNum}
              onChange={(e) => onSelectLesson(Number(e.target.value))}
              aria-label="Choose lesson"
            >
              {lessons.map((L) => (
                <option key={L.id} value={L.number}>
                  {L.number}. {lessonLabel(L.title)}
                </option>
              ))}
            </select>
            <button
              type="button"
              className="cur-crumb-arrow"
              onClick={() => onLessonDelta(1)}
              aria-label="Next lesson"
              title="Next lesson — rolls into the next class after the last one"
            >
              ›
            </button>
          </span>

          <span
            className="cur-path-ex"
            title={
              classTotal
                ? `Line ${classPos} of ${classTotal} in this class · ` +
                  `exercise ${exDisplay} of ${totalEx} in this set · ` +
                  `${linesDone + exDisplay} typed overall`
                : endless
                  ? `Exercise ${exDisplay} of ${totalEx} in this set · ${linesDone + exDisplay} done overall · keeps going`
                  : `Exercise ${exDisplay} of ${totalEx}`
            }
          >
            {/* Counting the whole class rather than the window: loading the
                next eight used to reset this to 1/8, which reads as looping
                back to the start when you've moved forward. */}
            {classTotal ? `${classPos} / ${classTotal}` : `${exDisplay} / ${totalEx}`}
            {endless ? <span className="cur-path-endless">keeps going</span> : null}
          </span>

          {/* Back / forward belong right after the thing they move. Pinned to
              the far right they read as unrelated to the path. */}
          <div
            className="cur-step"
            role="group"
            aria-label="Move through the curriculum"
          >
            <button
              type="button"
              className="cur-step-btn"
              onClick={() => onExerciseDelta(-1)}
              aria-label="Previous exercise"
              title="Back — rolls into the previous lesson at the start"
            >
              ‹
            </button>
            <button
              type="button"
              className="cur-step-btn"
              onClick={() => onExerciseDelta(1)}
              aria-label="Next exercise"
              title="Forward — rolls into the next lesson at the end"
            >
              ›
            </button>
          </div>
        </nav>
      </div>
    </div>
  );
}
