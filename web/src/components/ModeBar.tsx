/**
 * The row of module names that every screen has on top.
 *
 * The app grew the other way round. The LeetCode workspace was the whole
 * program, and each new thing — the workbook, the katas, the predict
 * puzzles, HTML and CSS — was bolted on as a full-screen takeover with a
 * "Back to code" button in the corner. That made the workspace the floor
 * everything else stood on: you could not go from the workbook to the
 * katas, only back to the editor and out again, and the editor was where
 * you landed whether or not it was what you came for.
 *
 * None of those modules is more fundamental than the others. LeetCode
 * practice is one of them, so it is one name in this row like the rest.
 *
 * The row is defined once, here, and rendered by every screen. That is
 * the part that has to be true: a module list assembled separately per
 * screen drifts within a week, and the whole value of a fixed row is
 * that the word you want is in the place you last saw it.
 */

import type { ReactNode } from "react";

/** Every module, in the order they sit in the row. */
export const MODES = [
  {
    /* First, because it answers the question you have when you sit
       down. Everything after it is for when you know what you want. */
    id: "session",
    label: "Quests",
    title: "Goals made of pieces from every mode, and the history of what you have played",
  },
  {
    id: "typing",
    label: "Typing",
    title: "Keyboard practice — key sections, symbols, speed and vocabulary",
  },
  {
    id: "fillgap",
    label: "Fill the gap",
    title: "A working program with pieces missing - one at first, then most of it",
  },
  {
    id: "workbook",
    label: "Workbook",
    title: "Pages of small exercises you solve by typing",
  },
  {
    id: "brain",
    label: "Brain Drills",
    title: "A minute of quick-fire Python, JavaScript and Dart reflexes a day, scored as your code age",
  },
  {
    /* From here on, easiest to hardest: putting lines back in order,
       then reading code, then writing it, then whole programs. */
    id: "magnets",
    label: "Magnets",
    title:
      "The lines of a working program, shuffled — put them back in order",
  },
  {
    id: "predict",
    label: "Predict",
    title: "Read the code and say what it prints, then watch it happen",
  },
  {
    id: "gotchas",
    label: "Gotchas",
    title: "Python and JavaScript quiz cards where the obvious answer is a trap - one at a time, endless",
  },
  {
    id: "styles",
    label: "HTML & CSS",
    title: "Read the markup and styles, say what the browser makes of it",
  },
  {
    id: "flutter",
    label: "Flutter",
    title: "Read Flutter widget code and say what it builds, lays out or rebuilds",
  },
  {
    id: "react",
    label: "React",
    title: "Read React components and say what they render, log or render again",
  },
  {
    id: "trace",
    label: "Trace",
    title: "Stop the program part way and say what a variable holds",
  },
  {
    id: "errors",
    label: "Errors",
    title: "Read the message, find the line, say what it is telling you",
  },
  {
    id: "lessons",
    label: "Lessons",
    title: "The patterns, taught — how to get from a question to a solution",
  },
  {
    /* The id stays "katas". It is written into saved progress and into
       the remembered-mode key, and renaming it would lose both for the
       sake of a word nobody sees. */
    id: "katas",
    label: "Forms",
    title:
      "Write the function, then walk it again — called with inputs you "
      + "haven't seen",
  },
  {
    id: "regex",
    label: "Regex",
    title: "Write a pattern that finds these strings and leaves those alone",
  },
  {
    id: "yourgame",
    label: "Your game",
    title: "Pick a starter game and make it yours, one mod at a time",
  },
  {
    id: "canvas",
    label: "Canvas",
    title: "Write JavaScript that draws and moves - build a real game a step at a time",
  },
  {
    id: "cases",
    label: "Case files",
    title: "A mystery in a database - query real PostgreSQL to solve it",
  },
  {
    id: "weblab",
    label: "Web Lab",
    title: "Break a practice web shop the way bug bounty hunters do - source, headers, JS, cookies, XSS, SQL injection",
  },
  {
    id: "puzzles",
    label: "Puzzles",
    title: "Solve part one, and part two changes the rules - same input, new question",
  },
  {
    id: "breakit",
    label: "Break it",
    title: "Working-looking code and its promise - find the input that breaks it, then a smaller one",
  },
  {
    id: "bughunt",
    label: "Bug Hunt",
    title: "A bug report and a program: reproduce it, find it, explain it, fix it",
  },
  {
    id: "tickets",
    label: "Tickets",
    title: "A team codebase and its ticket queue - make the change without breaking what worked",
  },
  {
    id: "leetcode",
    label: "Problems",
    title: "Interview problems by pattern, with the editor and the coach",
  },
  {
    id: "concepts",
    label: "Concepts",
    title: "Interview questions that aren't coding problems - plus each language's versions, history and culture",
  },
  {
    /* Watch-only, so it sits with the other reading modes at the end. */
    id: "slides",
    label: "Slides",
    title: "Short passive tutorials you watch - data types, syntax and patterns, one slide at a time",
  },
  {
    id: "reference",
    label: "Reference",
    title: "Cheat sheet and flashcards for the language you're in",
  },
] as const;

export type Mode = (typeof MODES)[number]["id"];

/** Whether a string is one of the modules, for reading back saved state. */
export function isMode(value: string): value is Mode {
  return MODES.some((m) => m.id === value);
}

/** Free mode is the editor with the exercises paused. It is picked like
 *  any tab and sits last in the row, at the far right. */
const FREE_TITLE = "Code anything you like, with the exercises paused";

export function ModeButtons({
  mode,
  freeMode,
  onPick,
  onFree,
}: {
  mode: Mode;
  /** Free mode is on (only ever together with the editor's screen). */
  freeMode: boolean;
  onPick: (next: Mode) => void;
  onFree: () => void;
}): ReactNode {
  const freeOn = freeMode && mode === "leetcode";
  return (
    <>
      {MODES.map((m) => {
        /* One tab is lit at a time. In free mode the editor's screen is
           the Free tab, not Problems, so picking Free puts Problems out
           the way every other pick does. */
        const on = m.id === "leetcode" ? mode === "leetcode" && !freeOn : m.id === mode;
        return (
          <button
            key={m.id}
            type="button"
            /* The current one is marked rather than removed. A row that
               drops the module you are in is a row that changes width and
               moves every other name along with it. */
            className={`ws-btn mode-btn${on ? " on" : ""}`}
            aria-current={on ? "page" : undefined}
            title={m.title}
            onClick={() => onPick(m.id)}
          >
            {m.label}
          </button>
        );
      })}
      <button
        type="button"
        className={`ws-btn mode-btn${freeOn ? " on" : ""}`}
        aria-current={freeOn ? "page" : undefined}
        title={FREE_TITLE}
        onClick={onFree}
      >
        Free mode
      </button>
    </>
  );
}
