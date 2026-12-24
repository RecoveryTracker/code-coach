import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type CSSProperties,
} from "react";
import {
  backFromReview,
  evaluateDrill,
  explainCode,
  fetchCurrentPractice,
  fetchHints,
  fetchMoreLines,
  gotoLesson,
  gotoProblem,
  navigateCurriculum,
  setDictationLevel,
  startReview,
  updateProgress,
} from "./api";
import { AdaptiveCoach } from "./components/AdaptiveCoach";
import { ExplainPanel } from "./components/ExplainPanel";
import { EditorPane } from "./components/EditorPane";
import { LanguagePicker } from "./components/LanguagePicker";
import { SkinPicker } from "./components/SkinPicker";
import { MomentumHud } from "./components/MomentumHud";
import { award } from "./lib/momentum";
import { ProgressPanel } from "./components/ProgressPanel";
import { ScriptLibrary } from "./components/ScriptLibrary";
import { StudyPanel } from "./components/StudyPanel";
import { runCommandFor, Terminal } from "./components/Terminal";
import { TypeTarget } from "./components/TypeTarget";
import Concepts from "./components/Concepts";
import Lessons from "./components/Lessons";
import Reference from "./components/Reference";
import Katas from "./components/Katas";
import Predict from "./components/Predict";
import { ModeButtons, isMode } from "./components/ModeBar";
import type { Mode } from "./components/ModeBar";
import Styles from "./components/Styles";
import Magnets from "./components/Magnets";
import BugHunt from "./components/BugHunt";
import CaseFiles from "./components/CaseFiles";
import BreakIt from "./components/BreakIt";
import FillGap from "./components/FillGap";
import { aimQuest } from "./lastKeys";
import YourGame from "./components/YourGame";
import WebLab from "./components/WebLab";
import BrainDrills from "./components/BrainDrills";
import Gotchas from "./components/Gotchas";
import Slides from "./components/Slides";
import CanvasMode from "./components/CanvasMode";
import FlutterMode from "./components/FlutterMode";
import ReactMode from "./components/ReactMode";
import Tickets from "./components/Tickets";
import Puzzles from "./components/Puzzles";
import RegexMode from "./components/RegexMode";
import Errors from "./components/Errors";
import TraceValue from "./components/TraceValue";
import Session from "./components/Session";
import Workbook from "./components/Workbook";
import TypingTrainer from "./components/TypingTrainer";
import {
  clearAllDrafts,
  clearDraft,
  type DraftSlot,
  loadDraft,
  loadPos,
  saveDraft,
  savePos,
  stampOf,
} from "./lib/drafts";
import type {
  DrillEvaluateResult,
  ExplainResult,
  PracticeSession,
  ProgressInfo,
  SyntaxHint,
} from "./types";

const DEBOUNCE_MS = 180;

/**
 * term  — terminal height
 * sideW — right column width (wide layout) / sideH — its height when stacked
 * ttH   — "Type this" height inside the right column; the rest is the problem
 */
type Layout = {
  term: number;
  sideW: number;
  sideH: number;
  ttH: number;
  /** "Explain my code" panel — it lives in the auto-sized coach strip, so
   *  without a fixed height it pushes the editor down as it fills. */
  explainH: number;
  /** The green/red coach message box. Fixed so it can't shove the editor;
   *  draggable so it can be a single line when you don't want the room. */
  msgH: number;
  /** "Watch it run" — diagrams need more room than prose, and how much
   *  depends on the structure, so it's yours to set. */
  vizH: number;
  /** Message box collapsed to a single line. The nav still shows the
   *  correct/wrong headline, so nothing is lost by folding it away. */
  msgCollapsed: boolean;
};

const DEFAULT_LAYOUT: Layout = {
  term: 140,
  sideW: 430,
  sideH: 300,
  ttH: 240,
  explainH: 200,
  // 64px ≈ three lines: enough for the usual "line N doesn't match / should
  // be / you typed" without reserving space that's normally empty.
  msgH: 64,
  vizH: 260,
  msgCollapsed: false,
};

/** Every pane keeps at least this much, so a drag can never hide one. */
const MIN_PANE = 90;
const MIN_EDITOR = 280;
/** Editor + right column together never shrink below this. */
const MIN_WORK = 320;
/**
 * …except when you're deliberately dragging a top panel bigger. Reserving the
 * full MIN_WORK left the explain panel a ceiling of ~120px, so it could never
 * be opened up enough to read. Expanding it is an explicit act — let the work
 * area yield down to this instead.
 */
const MIN_WORK_YIELD = 170;

function loadLayout(): Layout {
  try {
    const raw = localStorage.getItem("code-coach:workspace-layout-v5");
    if (raw) {
      const p = JSON.parse(raw) as Partial<Layout>;
      return { ...DEFAULT_LAYOUT, ...p };
    }
  } catch {
    /* ignore */
  }
  return DEFAULT_LAYOUT;
}

function clampNum(v: number, lo: number, hi: number): number {
  // hi can fall below lo on very small windows — lo wins, nothing collapses.
  return Math.max(lo, Math.min(v, Math.max(lo, hi)));
}

/** Matches the .ws-work stacking breakpoint in workspace.css. */
function isStacked(): boolean {
  return window.matchMedia("(max-width: 1050px)").matches;
}

const FREE_KEY = "code-coach:free-buffer";

/**
 * Which panes are on screen.
 *
 * On a short window there is not room for the menu, the target, the problem,
 * the editor and the terminal at once, and the answer to that is not to make
 * them all smaller — it is to put away the ones you are not using. Every one
 * of them can go.
 */
type Panes = {
  nav: boolean;
  target: boolean;
  study: boolean;
  editor: boolean;
  term: boolean;
};

const ALL_PANES: Panes = {
  nav: true,
  target: true,
  study: true,
  editor: true,
  term: true,
};

const PANES_KEY = "code-coach:panes-v1";

function loadPanes(): Panes {
  try {
    const raw = localStorage.getItem(PANES_KEY);
    if (raw) return { ...ALL_PANES, ...(JSON.parse(raw) as Partial<Panes>) };
  } catch {
    /* a bad blob shouldn't cost you the whole workspace */
  }
  return ALL_PANES;
}

/** What each toggle is called, in the order they appear on screen. */
const PANE_LABELS: { key: keyof Panes; label: string; title: string }[] = [
  { key: "nav", label: "Menu", title: "The class, lesson and exercise bar" },
  { key: "target", label: "Type this", title: "The line you're copying" },
  { key: "study", label: "Problem", title: "The question and its lesson" },
  { key: "editor", label: "Editor", title: "Where you type" },
  { key: "term", label: "Terminal", title: "Run output" },
];

/**
 * Class → Lesson → Exercise.
 * Exercises auto-advance when completed.
 * ← Back / Next → always steer between lessons (never grayed for "not done").
 * Free mode: coach off, plain coding.
 */
/** Which module you were last in, so a reload lands where you were. */
const MODE_KEY = "code-coach:mode";

export default function App() {
  const [session, setSession] = useState<PracticeSession | null>(null);
  const [progress, setProgress] = useState<ProgressInfo | null>(null);
  const [seedCode, setSeedCode] = useState("");
  const [editorRevision, setEditorRevision] = useState(0);
  const [result, setResult] = useState<DrillEvaluateResult | null>(null);
  const [hasRun, setHasRun] = useState(false);
  const [running, setRunning] = useState(false);
  const [ready, setReady] = useState(false);
  const [bootError, setBootError] = useState<string | null>(null);
  const [layout, setLayout] = useState<Layout>(loadLayout);
  const [watching, setWatching] = useState(false);
  const [freeMode, setFreeMode] = useState(false);
  // Free mode's "Explain my code": the coach's own walkthrough, asked for on
  // whatever is in the editor.
  const [freeExplainOpen, setFreeExplainOpen] = useState(false);
  const [freeExplanation, setFreeExplanation] = useState<ExplainResult | null>(null);
  const [freeExplainBusy, setFreeExplainBusy] = useState(false);
  const [freeExplainError, setFreeExplainError] = useState(false);
  const [progressOpen, setProgressOpen] = useState(false);

  /* Which module is open.
     Nine booleans before this, one per screen, which is nine ways to be
     in two places at once and no way to ask where you are. One value
     also makes "the row of names, with the current one marked" a thing
     that can be rendered rather than derived from nine flags. */
  const [mode, setMode] = useState<Mode>(() => {
    try {
      const saved = localStorage.getItem(MODE_KEY) ?? "";
      if (isMode(saved)) return saved;
    } catch {
      /* a blocked store is not worth refusing to start over */
    }
    // Not the editor. The app used to open there because it was the
    // only screen; landing there still says it is the important one.
    return "workbook";
  });

  const go = useCallback((next: Mode) => {
    setMode(next);
    try {
      localStorage.setItem(MODE_KEY, next);
    } catch {
      /* same */
    }
  }, []);

  /* The old names, so the screens below read as they did. Each was a
     piece of state that could disagree with the others; now each is a
     question about the one value. */
  const referenceOpen = mode === "reference";
  const stylesOpen = mode === "styles";
  const predictOpen = mode === "predict";
  const katasOpen = mode === "katas";
  const magnetsOpen = mode === "magnets";
  const errorsOpen = mode === "errors";
  const bughuntOpen = mode === "bughunt";
  const puzzlesOpen = mode === "puzzles";
  const regexOpen = mode === "regex";
  const casesOpen = mode === "cases";
  const breakitOpen = mode === "breakit";
  const yourgameOpen = mode === "yourgame";
  const weblabOpen = mode === "weblab";
  const flutterOpen = mode === "flutter";
  const reactOpen = mode === "react";
  const canvasOpen = mode === "canvas";
  const brainOpen = mode === "brain";
  const gotchasOpen = mode === "gotchas";
  const slidesOpen = mode === "slides";
  const ticketsOpen = mode === "tickets";
  const traceOpen = mode === "trace";
  const sessionOpen = mode === "session";
  const workbookOpen = mode === "workbook";
  const conceptsOpen = mode === "concepts";
  const lessonsOpen = mode === "lessons";
  const typingOpen = mode === "typing";
  // The typing trainer takes the whole screen: it listens on every keypress,
  // so it can't share a window with an editor that wants the same keys.
  // Lessons takes the whole screen for the same reason typing does: it is
  // reading, and reading in a side panel next to an editor is glancing.
  // Concepts is reading too, so it takes the screen for the same reason
  // Lessons does.
  // The workbook is the one screen you are producing on rather than reading,
  // so it takes the whole window the same way the editor does.
  const [panes, setPanes] = useState<Panes>(loadPanes);
  /**
   * Free mode's reminders. Not the coach: they say nothing about whether you
   * solved anything, only that a quote is open or a bracket never closes.
   * Off is a real option, because sometimes you are mid-thought and know.
   */
  const [hints, setHints] = useState<SyntaxHint[]>([]);
  const [hintsOn, setHintsOn] = useState(() => {
    try {
      return localStorage.getItem("code-coach:free-hints") !== "off";
    } catch {
      return true;
    }
  });
  /** Current exercise within the active lesson. */
  const [exerciseIndex, setExerciseIndex] = useState(0);
  const [exerciseDone, setExerciseDone] = useState(false);
  const exerciseIndexRef = useRef(0);
  const exerciseDoneRef = useRef(false);
  const autoAdvanceTimer = useRef<number | null>(null);

  const codeRef = useRef("");
  const drillRef = useRef<string | null>(null);
  /** Difficulty the current buffers belong to — part of the draft key. */
  const levelRef = useRef(1);
  /** Language the current buffers belong to — also part of the key. */
  const languageRef = useRef("python");
  /** Endless type-along window the current buffers belong to — likewise. */
  const windowRef = useRef(0);
  /** "dictation" (type-along) or "build" (from memory): which kind of success Momentum counts. */
  const roleRef = useRef("");

  /** The exercises on screen, so a draft can be stamped with its own. */
  const stepsRef = useRef<PracticeSession["steps"]>([]);

  const slotNow = useCallback((index?: number): DraftSlot => {
    const at = index ?? exerciseIndexRef.current;
    return {
      drillId: drillRef.current ?? "",
      index: at,
      level: levelRef.current,
      language: languageRef.current,
      window: windowRef.current,
      stamp: stampOf(stepsRef.current[at]),
    };
  }, []);
  const evalSeq = useRef(0);
  const debounce = useRef<number | null>(null);
  const shellRef = useRef<HTMLDivElement | null>(null);
  const workRef = useRef<HTMLDivElement | null>(null);
  const sideRef = useRef<HTMLDivElement | null>(null);
  const drag = useRef<
    "term" | "side" | "tt" | "explain" | "msg" | "viz" | null
  >(null);
  const freeModeRef = useRef(false);
  const hintsOnRef = useRef(true);

  exerciseIndexRef.current = exerciseIndex;
  exerciseDoneRef.current = exerciseDone;
  freeModeRef.current = freeMode;
  hintsOnRef.current = hintsOn;

  const score = useCallback(
    async (
      drillId: string,
      source: string,
      run: boolean,
      atIndex?: number,
    ) => {
      // Which exercise the student is on. Advance paths pass the new index
      // explicitly (the ref only updates on the next render), so the coach
      // message focuses on the line now shown in the box.
      const idx = atIndex ?? exerciseIndexRef.current;
      const seq = ++evalSeq.current;
      if (run) setRunning(true);
      if (!run) setWatching(true);
      try {
        const data = await evaluateDrill(drillId, source, run, idx);
        if (seq !== evalSeq.current || drillId !== drillRef.current) return;
        setResult((prev) => {
          if (!run && prev?.ran) {
            return {
              ...data,
              stdout: prev.stdout,
              stderr: prev.stderr,
              exit_code: prev.exit_code,
              ran: true,
            };
          }
          return data;
        });
        if (run) setHasRun(true);
        if (data.progress) setProgress(data.progress);

        // Current exercise complete → flag for auto-advance (not lesson jump).
        const curPassed = Boolean(data.checks[idx]?.passed);
        setExerciseDone(curPassed);
        // A real success: Run on a passing exercise, or the moment live checking
        // sees it pass. (Once a day per exercise: the server dedupes.)
        if (curPassed && (run || !exerciseDoneRef.current)) {
          const key = `${drillId}:${windowRef.current}:${idx}`;
          if (roleRef.current === "build") award("lesson", key);
          else award("drill", key);
        }
      } catch {
        setResult(
          (prev) =>
            prev && {
              ...prev,
              observation: "Coach couldn’t reach the server. Try Run again.",
              tone: "error",
              status: "error",
            },
        );
      } finally {
        if (run && seq === evalSeq.current) setRunning(false);
        if (!run && seq === evalSeq.current) setWatching(false);
      }
    },
    [],
  );

  /**
   * Load a practice session.
   * forceClean — only for explicit "Start over" / intentional reset.
   * preserveCode — keep this buffer (used when endless type-along loads more).
   * Never silently wipe the editor after the user has been typing.
   */
  const loadSession = useCallback(
    async (
      s: PracticeSession,
      forceClean = false,
      preserveCode?: string | null,
      /**
       * Land on this exercise instead of the one this language was left on.
       * Used when switching language: the point of switching is to see the
       * same problem written another way, so the position follows you rather
       * than each language keeping its own bookmark.
       */
      carryIndex?: number,
    ) => {
      setSession(s);
      stepsRef.current = s.steps;
      setProgress(s.progress);
      drillRef.current = s.drill_id;
      roleRef.current = s.lesson_role ?? "";
      levelRef.current = s.dictation_level ?? 1;
      languageRef.current = s.language ?? "python";
      windowRef.current = s.window ?? 0;

      // Resume where this lesson was left off. A fresh endless window
      // (preserveCode) and Start over (forceClean) both belong at the top.
      let startIndex = 0;
      if (carryIndex != null) {
        startIndex = Math.max(0, Math.min(carryIndex, s.steps.length - 1));
      } else if (preserveCode == null && !forceClean) {
        const saved = loadPos(
          s.drill_id,
          levelRef.current,
          languageRef.current,
          windowRef.current,
        );
        if (saved != null) {
          startIndex = Math.max(0, Math.min(saved, s.steps.length - 1));
        }
      }

      setExerciseIndex(startIndex);
      exerciseIndexRef.current = startIndex;
      setExerciseDone(false);
      if (autoAdvanceTimer.current) {
        window.clearTimeout(autoAdvanceTimer.current);
        autoAdvanceTimer.current = null;
      }

      const slot: DraftSlot = {
        drillId: s.drill_id,
        index: startIndex,
        level: levelRef.current,
        language: languageRef.current,
        window: windowRef.current,
        stamp: stampOf(s.steps[startIndex]),
      };

      let initial = s.starter;
      if (preserveCode != null) {
        // Keep what the user already typed (next endless window)
        initial = preserveCode;
        saveDraft(slot, preserveCode);
      } else if (forceClean) {
        // Only this exercise. Clearing the whole lesson from here would throw
        // away work on every other exercise in it.
        clearDraft(slot);
        initial = s.starter;
      } else {
        const draft = loadDraft(slot);
        if (draft != null && draft !== "") {
          initial = draft;
        }
      }

      codeRef.current = initial;
      setSeedCode(initial);
      setEditorRevision((n) => n + 1);
      setHasRun(false);
      setResult(null);
      await score(s.drill_id, initial, false, startIndex);
    },
    [score],
  );

  const loadSessionRef = useRef(loadSession);
  loadSessionRef.current = loadSession;

  /**
   * Move to another exercise in the same lesson: bank the current buffer under
   * its own slot, then show whatever that exercise had (or a blank starter).
   */
  const goToExercise = useCallback(
    (next: number, starter: string) => {
      saveDraft(slotNow(), codeRef.current);

      const incoming = loadDraft(slotNow(next));
      const text = incoming ?? starter;

      exerciseIndexRef.current = next;
      setExerciseIndex(next);
      setExerciseDone(false);
      codeRef.current = text;
      setSeedCode(text);
      setEditorRevision((n) => n + 1);

      const id = drillRef.current;
      if (id) {
        savePos(id, levelRef.current, next, languageRef.current, windowRef.current);
        void score(id, text, false, next);
      }
    },
    [score, slotNow],
  );

  /** Advance to next *exercise* inside the lesson (automatic when complete). */
  const advanceExercise = useCallback(() => {
    if (!session || freeModeRef.current) return;
    const next = exerciseIndexRef.current + 1;
    const total = session.steps.length;

    if (next >= total) {
      setExerciseDone(false);
      // Foundations type-along is endless — next window, keep editor contents
      if (session.endless || session.drill_id === "class-1-dictation") {
        void (async () => {
          try {
            const keep = codeRef.current;
            const s = await fetchMoreLines();
            // Running out of a class moves on to the next one. Carrying the
            // buffer there would open the new class with the last line of the
            // old one already typed in.
            const carry = s.class_id === session.class_id ? keep : null;
            await loadSessionRef.current(s, false, carry);
          } catch {
            /* stay at end of window */
            setExerciseIndex(Math.max(0, total - 1));
          }
        })();
        return;
      }
      setExerciseIndex(total);
      // Finished supporting review → back to prior lesson, restoring its work
      if (session.is_review) {
        void (async () => {
          try {
            const s = await backFromReview();
            await loadSessionRef.current(s, false);
          } catch {
            /* stay */
          }
        })();
      }
      return;
    }

    goToExercise(next, session.starter);
  }, [session, goToExercise]);

  // No auto-advance. A correct answer lights up Continue and waits there, so
  // the finished code stays on screen to be read.

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        // Soft settings — don't hard-fail boot if this races
        try {
          await updateProgress({ mode: "progressive", coach_level: 1 });
        } catch {
          /* continue */
        }
        if (cancelled) return;
        const current = await fetchCurrentPractice();
        if (cancelled) return;
        await loadSession(current);
        if (!cancelled) setReady(true);
      } catch (e) {
        if (!cancelled) {
          setBootError(
            e instanceof Error ? e.message : "API error",
          );
        }
      }
    })();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(PANES_KEY, JSON.stringify(panes));
    } catch {
      /* ignore */
    }
  }, [panes]);

  useEffect(() => {
    try {
      localStorage.setItem("code-coach:free-hints", hintsOn ? "on" : "off");
    } catch {
      /* ignore */
    }
    if (!hintsOn) setHints([]);
  }, [hintsOn]);

  const togglePane = useCallback((key: keyof Panes) => {
    setPanes((p) => ({ ...p, [key]: !p[key] }));
  }, []);

  const onChange = useCallback(
    (v: string) => {
      codeRef.current = v;
      if (freeModeRef.current) {
        try {
          localStorage.setItem(FREE_KEY, v);
        } catch {
          /* ignore */
        }
        if (debounce.current) window.clearTimeout(debounce.current);
        debounce.current = window.setTimeout(() => {
          debounce.current = null;
          if (!hintsOnRef.current) {
            setHints([]);
            return;
          }
          void (async () => {
            try {
              const got = await fetchHints(
                codeRef.current,
                languageRef.current,
              );
              setHints(got.hints);
            } catch {
              /* a reminder that cannot be fetched is not worth a message */
            }
          })();
        }, DEBOUNCE_MS);
        return;
      }
      if (debounce.current) window.clearTimeout(debounce.current);
      debounce.current = window.setTimeout(() => {
        debounce.current = null;
        const id = drillRef.current;
        if (!id) return;
        saveDraft(slotNow(), codeRef.current);
        void score(id, codeRef.current, false);
      }, DEBOUNCE_MS);
    },
    [score],
  );

  const onRun = useCallback(() => {
    if (debounce.current) {
      window.clearTimeout(debounce.current);
      debounce.current = null;
    }
    if (freeModeRef.current) {
      // free mode: still allow run via evaluate with empty drill? use last drill id
      const id = drillRef.current;
      if (!id) return;
      void score(id, codeRef.current, true);
      return;
    }
    const id = drillRef.current;
    if (!id) return;
    saveDraft(slotNow(), codeRef.current);
    void score(id, codeRef.current, true);
  }, [score, slotNow]);

  /**
   * Open one problem, from a lesson. Lands on the exercise the server says
   * the problem sits at rather than the top of its window, and leaves the
   * Lessons screen so you arrive in the editor.
   */
  const openProblem = useCallback(
    async (patternId: string, problemNumber: number) => {
      if (drillRef.current) saveDraft(slotNow(), codeRef.current);
      try {
        const next = await gotoProblem(patternId, problemNumber);
        await loadSession(next, false, null, next.jump_to_exercise ?? undefined);
        go("leetcode");
      } catch {
        /* stay in the lesson rather than half-navigating */
      }
    },
    [loadSession, slotNow],
  );

  const jumpTo = useCallback(
    async (body: {
      class_id?: string;
      lesson_number?: number;
      class_delta?: number;
      lesson_delta?: number;
    }) => {
      // Save the lesson you're leaving so you can come back and study it or
      // keep going. Arrive with forceClean=false so loadSession restores the
      // target lesson's saved work (or its starter on a first visit) instead
      // of wiping it.
      if (drillRef.current) saveDraft(slotNow(), codeRef.current);
      try {
        const next = await navigateCurriculum(body);
        await loadSession(next, false);
      } catch {
        try {
          // fallback for older API
          const next = await gotoLesson(body.lesson_number, body.class_id);
          await loadSession(next, false);
        } catch {
          /* stay */
        }
      }
    },
    [loadSession],
  );

  const onDictationLevel = useCallback(
    async (level: number) => {
      try {
        // Bank this level's work under its own slot, then let loadSession pull
        // up whatever that difficulty had. Carrying the buffer across meant a
        // level-1 single line sat in the editor when level 5 asked for a whole
        // function.
        saveDraft(slotNow(), codeRef.current);
        const s = await setDictationLevel(level);
        await loadSession(s, false);
      } catch {
        /* stay */
      }
    },
    [loadSession, slotNow],
  );

  /**
   * The class one step either side of the current one, or null at the ends.
   * Used to carry the *same lesson* across a class boundary.
   */
  const adjacentClass = useCallback(
    (delta: number): string | null => {
      const list = session?.curriculum ?? [];
      const here = list.findIndex((c) => c.id === session?.class_id);
      if (here < 0) return null;
      const target = list[here + delta];
      return target ? target.id : null;
    },
    [session],
  );

  /**
   * Stepping exercises never changes what kind of practice you're doing.
   *
   * Running off either end moves to the next/previous CLASS at the same lesson
   * number — type-along stays type-along, build-from-memory stays
   * build-from-memory. It used to roll into the next lesson of the same class,
   * which silently switched you from typing to building mid-flow.
   */
  const onExerciseDelta = useCallback(
    (d: number) => {
      if (!session) return;
      const total = session.steps.length;
      const next = exerciseIndexRef.current + d;
      const lesson = session.lesson_number ?? 1;

      if (next < 0) {
        const prev = adjacentClass(-1);
        if (prev) void jumpTo({ class_id: prev, lesson_number: lesson });
        return;
      }

      if (next >= total) {
        // An endless type-along has more of its own material — load the next
        // window rather than leaving the class.
        if (session.endless || session.drill_id === "class-1-dictation") {
          void (async () => {
            try {
              const keep = codeRef.current;
              const s = await fetchMoreLines();
              const carry = s.class_id === session.class_id ? keep : null;
              await loadSessionRef.current(s, false, carry);
            } catch {
              /* stay */
            }
          })();
          return;
        }
        const following = adjacentClass(1);
        if (following) void jumpTo({ class_id: following, lesson_number: lesson });
        return;
      }

      goToExercise(next, session.starter);
    },
    [session, goToExercise, jumpTo, adjacentClass],
  );

  const onReview = useCallback(
    async (skillId: string) => {
      try {
        if (skillId === "lesson1" && session?.class_id) {
          await jumpTo({ class_id: session.class_id, lesson_number: 1 });
          return;
        }
        // Keep the main lesson's work before detouring into review practice.
        if (drillRef.current) saveDraft(slotNow(), codeRef.current);
        const next = await startReview(skillId);
        await loadSession(next, false);
      } catch {
        /* stay */
      }
    },
    [loadSession, jumpTo, session],
  );

  const onBackFromReview = useCallback(async () => {
    // Returning from review restores the lesson's saved work, not a blank slate.
    if (drillRef.current) saveDraft(slotNow(), codeRef.current);
    try {
      const next = await backFromReview();
      await loadSession(next, false);
    } catch {
      /* stay */
    }
  }, [loadSession]);

  const toggleFreeMode = useCallback(() => {
    if (!freeMode) {
      // entering free mode — snapshot free buffer or current code
      try {
        const existing = localStorage.getItem(FREE_KEY);
        const buf = existing ?? codeRef.current;
        localStorage.setItem(FREE_KEY, buf);
        codeRef.current = buf;
        setSeedCode(buf);
        setEditorRevision((n) => n + 1);
      } catch {
        /* */
      }
      setFreeMode(true);
      return;
    }
    // leaving free mode — save free buffer, restore lesson
    try {
      localStorage.setItem(FREE_KEY, codeRef.current);
    } catch {
      /* */
    }
    setFreeMode(false);
    if (session) void loadSession(session, false);
  }, [freeMode, session, loadSession]);

  /**
   * Free mode from wherever you are, in one click.
   *
   * It lives in the editor — it pauses the exercise session and hands
   * that editor over to you — but it is reached constantly and from
   * everywhere, so the row carries it on every screen rather than
   * making it a trip to the editor and then a second click. From
   * another module this means "take me there and turn it on", which is
   * the thing that was two clicks; from the editor it toggles, which is
   * what the button has always done.
   */
  const openFreeMode = useCallback(() => {
    // The Free tab only ever turns Free mode on, like any other tab: to
    // leave it you pick another tab.
    if (mode !== "leetcode") go("leetcode");
    if (!freeMode) toggleFreeMode();
  }, [mode, go, freeMode, toggleFreeMode]);

  /**
   * Picking a tab. Free mode is a tab like the rest, so picking anything
   * else switches it off: LeetCode on the editor's own screen gets the
   * exercises back, and any other tab leaves the editor.
   */
  const pickMode = useCallback(
    (next: Mode) => {
      if (freeMode) toggleFreeMode();
      go(next);
    },
    [freeMode, toggleFreeMode, go],
  );

  /**
   * Clamp every stored size against what's actually on screen right now.
   *
   * The terminal's ceiling is measured, not guessed: the header and coach
   * strip are `auto` rows, so a hardcoded reserve let the terminal squeeze the
   * work area down to ~100px and crush the study panel to a sliver.
   */
  const clampLayout = useCallback((L: Layout): Layout => {
    const shell = shellRef.current?.getBoundingClientRect();
    const work = workRef.current?.getBoundingClientRect();
    const side = sideRef.current?.getBoundingClientRect();
    const next = { ...L };

    if (shell) {
      // Everything above the work area (header + coach strip) plus the
      // work area's own floor is off-limits to the terminal.
      const chrome = work ? work.top - shell.top : 120;
      next.term = clampNum(L.term, 80, shell.height - chrome - MIN_WORK - 6);

      // The explain and message panels sit inside that chrome, so each one's
      // ceiling is whatever is left once the rest of the strip, the terminal
      // and a (reduced) work floor have taken their share.
      const room = (el: Element | null, floor: number) => {
        const own = el ? el.getBoundingClientRect().height : 0;
        return shell.height - (chrome - own) - MIN_WORK_YIELD - next.term - 6 - floor;
      };

      // Fixed range, deliberately NOT measured against remaining space: this
      // is a stored preference, and squeezing it on every reflow would
      // overwrite the size you chose. The explain clamp below measures real
      // chrome (which includes this box), so the work floor is still safe.
      next.msgH = clampNum(L.msgH, 26, 260);

      const explainEl = document.querySelector(".coach-explain");
      if (explainEl) {
        next.explainH = clampNum(L.explainH, 90, room(explainEl, 0));
      }
      const vizEl = document.querySelector(".coach-viz");
      if (vizEl) {
        next.vizH = clampNum(L.vizH, 120, room(vizEl, 0));
      }
    }
    if (work) {
      if (isStacked()) {
        next.sideH = clampNum(L.sideH, MIN_PANE * 2, work.height - MIN_PANE - 6);
      } else {
        next.sideW = clampNum(L.sideW, 260, work.width - MIN_EDITOR - 6);
      }
    }
    // Side height follows from the two above, so clamp ttH against the space
    // the side column will actually have, not the space it has this frame.
    const sideH = isStacked() ? next.sideH : (work?.height ?? side?.height ?? 0);
    if (sideH > 0) {
      next.ttH = clampNum(L.ttH, MIN_PANE, sideH - MIN_PANE - 6);
    }
    return next;
  }, []);

  const sameLayout = (a: Layout, b: Layout) =>
    a.term === b.term &&
    a.sideW === b.sideW &&
    a.sideH === b.sideH &&
    a.ttH === b.ttH &&
    a.explainH === b.explainH &&
    a.msgH === b.msgH &&
    a.vizH === b.vizH &&
    a.msgCollapsed === b.msgCollapsed;

  useEffect(() => {
    const move = (e: PointerEvent) => {
      if (!drag.current || !shellRef.current) return;
      const shell = shellRef.current.getBoundingClientRect();
      const work = workRef.current?.getBoundingClientRect();
      const side = sideRef.current?.getBoundingClientRect();

      setLayout((L) => {
        let raw = L;
        if (drag.current === "term") {
          raw = { ...L, term: shell.bottom - e.clientY };
        } else if (drag.current === "side" && work) {
          raw = isStacked()
            ? { ...L, sideH: work.bottom - e.clientY }
            : { ...L, sideW: work.right - e.clientX };
        } else if (drag.current === "tt" && side) {
          raw = { ...L, ttH: e.clientY - side.top };
        } else if (drag.current === "explain") {
          const box = document.querySelector(".coach-explain");
          if (box) {
            raw = { ...L, explainH: e.clientY - box.getBoundingClientRect().top };
          }
        } else if (drag.current === "msg") {
          const box = document.querySelector(".coach-msg");
          if (box) {
            raw = { ...L, msgH: e.clientY - box.getBoundingClientRect().top };
          }
        } else if (drag.current === "viz") {
          const box = document.querySelector(".coach-viz");
          if (box) {
            raw = { ...L, vizH: e.clientY - box.getBoundingClientRect().top };
          }
        }
        const next = clampLayout(raw);
        return sameLayout(next, L) ? L : next;
      });
    };
    const up = () => {
      if (!drag.current) return;
      drag.current = null;
      document.body.classList.remove("is-resizing");
      try {
        localStorage.setItem(
          "code-coach:workspace-layout-v5",
          JSON.stringify(layout),
        );
      } catch {
        /* ignore */
      }
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
    return () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
    };
  }, [layout, clampLayout]);

  // Shrinking the window (or switching to the stacked layout) can leave a
  // stored size larger than the space that's left.
  useEffect(() => {
    const reclamp = () =>
      setLayout((L) => {
        const next = clampLayout(L);
        return sameLayout(next, L) ? L : next;
      });
    reclamp();
    window.addEventListener("resize", reclamp);
    return () => window.removeEventListener("resize", reclamp);
  }, [ready, freeMode, clampLayout]);

  // Ctrl+Enter runs the code. It listens on the window so it works from
  // anywhere in the workspace, which means it also has to know when it is
  // NOT the workspace: every takeover screen covers the editor, none of them
  // has anything to run, and the Workbook uses the same chord for its own
  // check — so it was checking an exercise and running the editor behind it
  // at the same time.
  const takeoverOpen =
    workbookOpen || lessonsOpen || conceptsOpen || referenceOpen || typingOpen;

  // A takeover screen unmounts the editor, and the next one is built from
  // seedCode. That is not updated per keystroke on purpose, so without this
  // the editor came back holding whatever was last loaded into it — going to
  // the Workbook and back threw away everything typed since.
  useEffect(() => {
    if (!takeoverOpen) return;
    setSeedCode(codeRef.current);
  }, [takeoverOpen]);
  useEffect(() => {
    if (takeoverOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (!(e.metaKey || e.ctrlKey) || e.key !== "Enter") return;
      if ((e.target as HTMLElement)?.closest?.(".monaco-editor")) return;
      e.preventDefault();
      onRun();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onRun, takeoverOpen]);

  if (bootError) {
    return (
      <div className="ws-boot">
        <h1>Code Coach</h1>
        <p>Can’t reach the API.</p>
        <p className="muted">{bootError}</p>
      </div>
    );
  }

  if (!ready || !session) {
    return <div className="ws-boot">Starting workspace…</div>;
  }

  const checks =
    result?.checks ??
    session.steps.map((s) => ({ label: s.label, passed: false }));

  /**
   * Clear the editor for the exercise you're looking at — nothing else.
   * It deliberately doesn't touch the other exercises' buffers or move you off
   * this one: a button on the main toolbar shouldn't be able to destroy work
   * you can't currently see.
   */
  const onStartOver = () => {
    if (!session) return;
    clearDraft(slotNow());
    const blank = session.starter;
    codeRef.current = blank;
    setSeedCode(blank);
    setEditorRevision((n) => n + 1);
    setExerciseDone(false);
    setHasRun(false);
    setResult(null);
    const id = drillRef.current;
    if (id) void score(id, blank, false, exerciseIndexRef.current);
  };

  // App-level actions. These used to own a whole 44px header row of their own;
  // they now ride along on the coach line, which buys that height back for the
  // editor.
  // Reload the session so drills, starter and editor mode all come back in the
  // new language — but stay on the exercise you were on, so switching shows you
  // the same problem in the other language.
  // A quest's Go into Workbook or Brain Drills in another language: switch and WAIT for the session to reload, so
  // the mode mounts in the new language and its one-shot aim is read against the right book.
  const switchLanguage = async (id: string) => {
    await updateProgress({ language: id });
    await loadSession(await fetchCurrentPractice(), false, null, exerciseIndexRef.current);
  };

  const onLanguageChanged = () => {
    const stayOn = exerciseIndexRef.current;
    void (async () => {
      try {
        await loadSession(await fetchCurrentPractice(), false, null, stayOn);
      } catch {
        /* stay */
      }
    })();
  };

  /* The controls every screen carries, defined once and rendered by
     both rows — the panels' bar below and the editor's own toolbar.
     Two copies of this list is how a module gets added to one row and
     not the other, which is the drift this whole arrangement exists to
     stop. */
  const moduleRow = (
    <ModeButtons mode={mode} freeMode={freeMode} onPick={pickMode} onFree={openFreeMode} />
  );

  const refreshFreeExplanation = async () => {
    if (freeExplainBusy) return;
    setFreeExplainBusy(true);
    setFreeExplainError(false);
    try {
      setFreeExplanation(await explainCode(codeRef.current));
    } catch {
      setFreeExplainError(true);
    } finally {
      setFreeExplainBusy(false);
    }
  };

  const toggleFreeExplain = () => {
    if (!freeExplainOpen) void refreshFreeExplanation();
    setFreeExplainOpen((open) => !open);
  };

  const toolbar = (
    <div className="ws-top-actions">
      {/* Only the editor's own controls. The language, the skin and the
          row of modes are in the top bar every screen shares - this row
          used to carry its own copy of them, which put the modes in a
          different place here and let the editor's buttons push them
          about. */}
      <ScriptLibrary
        source={freeMode ? "free" : "lesson"}
        getCode={() => codeRef.current}
        setCode={(code) => {
          codeRef.current = code;
          setSeedCode(code);
          setEditorRevision((n) => n + 1);
          if (freeMode) {
            try {
              localStorage.setItem(FREE_KEY, code);
            } catch {
              /* */
            }
          } else if (drillRef.current) {
            saveDraft(slotNow(), code);
            void score(drillRef.current, code, false);
          }
        }}
      />
      {!freeMode ? (
        <button
          type="button"
          className="ws-btn"
          onClick={onStartOver}
          title="Clear the editor for this exercise only — your other exercises are untouched"
        >
          Clear editor
        </button>
      ) : null}
      <button
        type="button"
        className="ws-btn primary"
        onClick={onRun}
        disabled={running}
      >
        {running ? "Running…" : "Run"}
      </button>
    </div>
  );

  // The name lives in the shared top bar; the coach line no longer needs it.
  const brand = null;

  // The reading screens each show one language's material, so the picker
  // belongs on them too rather than only behind a trip back to the editor.
  const viewingLanguage = session?.language ?? "python";
  const panelLanguage = (
    <LanguagePicker current={viewingLanguage} onChanged={onLanguageChanged} />
  );

  /* The row every screen wears. Same names, same order, same place,
     whichever module you are in — including the editor, which used to
     be the only screen that had them and is now one of the nine.

     The language picker rides along because every module shows one
     language's material. Free mode does not: it reshapes the editor's
     panes and pauses the exercise session, which means nothing on the
     other eight, and a button that does nothing on most screens is
     worse than one you have to go somewhere to find. */
  // The Progress button is in this bar on every screen, so its panel has
  // to come with the bar. It used to be drawn only by the LeetCode
  // screen, which made the button do nothing everywhere else.
  const modeBar = (
    <>
      <div className="typing-topbar mode-bar">
        {/* The settings, on the left and apart from the tabs: the
            language and the look change the whole app and the progress
            panel is a place, not a mode, so none of them behaves like a
            tab. Everything to the right is a tab, Free mode included. */}
        <div className="mode-bar-left">
          {/* The level and streak sit above the buttons. */}
          <MomentumHud
            onStart={() => pickMode("session")}
            onGo={(id) => {
              if (isMode(id)) pickMode(id);
            }}
          />
          <div className="mode-bar-left-row">
            {panelLanguage}
            <SkinPicker />
            <button
              type="button"
              className={`ws-btn row-btn${progressOpen ? " on" : ""}`}
              onClick={() => setProgressOpen((o) => !o)}
              aria-pressed={progressOpen}
              title="Skills, type-along lines, and what's due for review"
            >
              Progress
            </button>
          </div>
        </div>
        <div className="panel-actions mode-tabs">{moduleRow}</div>
      </div>
      {progressOpen && progress && session ? (
        <ProgressPanel
          progress={progress}
          session={session}
          onClose={() => setProgressOpen(false)}
          onGotoClass={(id) => {
            setProgressOpen(false);
            go("leetcode");
            void jumpTo({ class_id: id, lesson_number: 1 });
          }}
          onClearAll={() => {
            clearAllDrafts();
            void loadSession(session, true);
          }}
        />
      ) : null}
    </>
  );

  if (referenceOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Reference language={viewingLanguage} />
      </div>
    );
  }

  if (stylesOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Styles />
      </div>
    );
  }

  if (sessionOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Session go={go} onLanguage={switchLanguage} />
      </div>
    );
  }

  if (traceOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <TraceValue language={viewingLanguage} />
      </div>
    );
  }

  if (errorsOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Errors language={viewingLanguage} />
      </div>
    );
  }

  if (bughuntOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <BugHunt language={viewingLanguage} />
      </div>
    );
  }

  if (puzzlesOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Puzzles language={viewingLanguage} />
      </div>
    );
  }

  if (regexOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <RegexMode language={viewingLanguage} />
      </div>
    );
  }

  if (ticketsOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Tickets language={viewingLanguage} />
      </div>
    );
  }

  if (brainOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        {/* Brain Drills follows the language picker at the top, like every other mode. */}
        <BrainDrills
          appLanguage={viewingLanguage}
          onChangeLanguage={(id) => {
            void (async () => {
              try {
                await updateProgress({ language: id });
                onLanguageChanged();
              } catch {
                /* stay on the current language */
              }
            })();
          }}
        />
      </div>
    );
  }

  if (slidesOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        {/* Slides follows the language picker at the top, like Brain Drills. */}
        <Slides
          language={viewingLanguage}
          onChangeLanguage={(id) => {
            void (async () => {
              try {
                await updateProgress({ language: id });
                onLanguageChanged();
              } catch {
                /* stay on the current language */
              }
            })();
          }}
        />
      </div>
    );
  }

  if (gotchasOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Gotchas language={viewingLanguage} />
      </div>
    );
  }

  if (canvasOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <CanvasMode />
      </div>
    );
  }

  if (flutterOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <FlutterMode />
      </div>
    );
  }

  if (reactOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <ReactMode />
      </div>
    );
  }

  if (casesOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <CaseFiles />
      </div>
    );
  }

  if (yourgameOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <YourGame />
      </div>
    );
  }

  if (mode === "fillgap") {
    return (
      <div className="typing-shell">
        {modeBar}
        {/* The last step of a page is the Workbook's empty box, so it opens on that page. */}
        <FillGap
          language={viewingLanguage}
          onWorkbook={(pageId) => {
            const next = aimQuest("workbook", pageId);
            if (next) go(next);
          }}
        />
      </div>
    );
  }

  if (breakitOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        {/* Break it follows the language picker at the top, like Slides. */}
        <BreakIt
          language={viewingLanguage}
          onChangeLanguage={(id) => {
            void (async () => {
              try {
                await updateProgress({ language: id });
                onLanguageChanged();
              } catch {
                /* stay on the current language */
              }
            })();
          }}
        />
      </div>
    );
  }

  if (weblabOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <WebLab />
      </div>
    );
  }

  if (magnetsOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Magnets language={viewingLanguage} />
      </div>
    );
  }

  if (predictOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Predict language={viewingLanguage} />
      </div>
    );
  }

  if (katasOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Katas language={viewingLanguage} />
      </div>
    );
  }

  if (workbookOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Workbook language={viewingLanguage} />
      </div>
    );
  }

  if (conceptsOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Concepts language={viewingLanguage} />
      </div>
    );
  }

  if (lessonsOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <Lessons
          language={viewingLanguage}
          onOpenProblem={(patternId, problemNumber) =>
            void openProblem(patternId, problemNumber)
          }
        />
      </div>
    );
  }

  if (typingOpen) {
    return (
      <div className="typing-shell">
        {modeBar}
        <TypingTrainer language={viewingLanguage} />
      </div>
    );
  }

  return (
    <div
      className={
        "ws-shell ws-shell-stack" +
        (panes.nav ? "" : " no-nav") +
        (panes.term ? "" : " no-term")
      }
      ref={shellRef}
      style={
        {
          "--term-h": `${layout.term}px`,
          "--side-w": `${layout.sideW}px`,
          "--side-h": `${layout.sideH}px`,
          "--tt-h": `${layout.ttH}px`,
          "--explain-h": `${layout.explainH}px`,
          "--msg-h": `${layout.msgCollapsed ? 26 : layout.msgH}px`,
          "--viz-h": `${layout.vizH}px`,
        } as CSSProperties
      }
    >
      {/* The pane switches. Fixed, tiny, and never hidden — whatever else
          you put away, this is how you get it back. */}
      <div className="ws-panes" role="group" aria-label="Show and hide panes">
        {PANE_LABELS.map(({ key, label, title }) => (
          <button
            key={key}
            type="button"
            className={`ws-pane-btn${panes[key] ? " on" : ""}`}
            aria-pressed={panes[key]}
            title={title}
            onClick={() => togglePane(key)}
          >
            {label}
          </button>
        ))}
      </div>

      {/* The top bar every screen shares, so this one matches the rest. */}
      <div className="ws-modebar-row">{modeBar}</div>

      {/* Coach strip — the editor's own buttons ride on its first line. */}
      {!panes.nav ? null : freeMode ? (
        <div className="coach-banner free-banner">
          <div className="cur-nav-line">
            <span className="coach-banner-done">
              {/* No standing message here: it pushed the buttons onto a new
                  line, and the Free mode button is already blue when it is on. The
                  reminders stay on one line, cut short rather than taller,
                  so they can come and go without moving anything. */}
              {hints.length > 0 && hintsOn ? (
                <span
                  className="free-hints"
                  title={hints.map((h) => `line ${h.line}: ${h.message}`).join("\n")}
                >
                  {hints.map((h, i) => (
                    <span className="free-hint" key={i}>
                      <span className="free-hint-line">line {h.line}</span>
                      {h.message}
                    </span>
                  ))}
                </span>
              ) : null}
            </span>
            <button
              type="button"
              className={`free-hints-toggle${hintsOn ? " on" : ""}`}
              onClick={() => setHintsOn((on) => !on)}
              aria-pressed={hintsOn}
              title={
                hintsOn
                  ? "Reminders about quotes, brackets and blocks are on"
                  : "No reminders — you're on your own"
              }
            >
              Reminders {hintsOn ? "on" : "off"}
            </button>
            {session?.can_explain !== false ? (
              <button
                type="button"
                className={`coach-chat-toggle${freeExplainOpen ? " active" : ""}`}
                onClick={toggleFreeExplain}
                title="Say in plain English what the code in the editor does"
              >
                {freeExplainOpen ? "Hide explain" : "Explain my code"}
              </button>
            ) : null}
            {brand}
            {toolbar}
          </div>
          {freeExplainOpen && session?.can_explain !== false ? (
            <ExplainPanel
              explanation={freeExplanation}
              busy={freeExplainBusy}
              error={freeExplainError}
              onRefresh={() => void refreshFreeExplanation()}
              onGripDown={() => {
                drag.current = "explain";
                document.body.classList.add("is-resizing");
              }}
            />
          ) : null}
        </div>
      ) : (
        <AdaptiveCoach
          session={session}
          result={result}
          checks={checks}
          exerciseIndex={exerciseIndex}
          exerciseDone={exerciseDone}
          onClassDelta={(d) => void jumpTo({ class_delta: d })}
          onLessonDelta={(d) => void jumpTo({ lesson_delta: d })}
          onExerciseDelta={onExerciseDelta}
          onSelectClass={(id) =>
            // Keep the lesson you are on rather than dropping to 1. Picking
            // a different pattern while working from memory should give you
            // that pattern from memory, not throw you back to typing along.
            // goto_position clamps, so a class with fewer lessons lands on
            // its last one instead of erroring.
            void jumpTo({
              class_id: id,
              lesson_number: session?.lesson_number ?? 1,
            })
          }
          onSelectLesson={(n) => void jumpTo({ lesson_number: n })}
          onContinue={advanceExercise}
          onExplainDragStart={() => {
            drag.current = "explain";
            document.body.classList.add("is-resizing");
          }}
          onMsgDragStart={() => {
            if (layout.msgCollapsed) return;
            drag.current = "msg";
            document.body.classList.add("is-resizing");
          }}
          msgCollapsed={layout.msgCollapsed}
          onToggleMsg={() =>
            setLayout((L) => {
              const next = { ...L, msgCollapsed: !L.msgCollapsed };
              try {
                localStorage.setItem(
                  "code-coach:workspace-layout-v5",
                  JSON.stringify(next),
                );
              } catch {
                /* ignore */
              }
              return next;
            })
          }
          onVizDragStart={() => {
            drag.current = "viz";
            document.body.classList.add("is-resizing");
          }}
          onBackFromReview={onBackFromReview}
          watching={watching}
          getCode={() => codeRef.current}
          brand={brand}
          toolbar={toolbar}
        />
      )}

      {/* Editor left, code-to-type right. Stacks below ~1050px so the
          target block never squeezes the editor into a gutter. */}
      <div
        className={
          "ws-work" +
          (freeMode ? " solo" : "") +
          (panes.editor ? "" : " no-editor") +
          (panes.target || panes.study ? "" : " no-side")
        }
        ref={workRef}
      >
        {panes.editor ? (
        <div className="ws-editor">
          <EditorPane
            code={seedCode}
            revision={editorRevision}
            onChange={onChange}
            onRun={onRun}
            language={session.editor_language ?? "python"}
            fileName={runCommandFor(session.language ?? "python").file}
          />
        </div>
        ) : null}
        {!freeMode && panes.editor && (panes.target || panes.study) ? (
          <>
            <div
              className="ws-split-col"
              onPointerDown={(e) => {
                e.preventDefault();
                drag.current = "side";
                document.body.classList.add("is-resizing");
              }}
            />
            {/* Right column: what to type on top, the problem it comes from
                below, with a divider you can slide between them. */}
          </>
        ) : null}
        {!freeMode && (panes.target || panes.study) ? (
            <div
              className={
                "ws-side" +
                (panes.target ? "" : " no-target") +
                (panes.study ? "" : " no-study")
              }
              ref={sideRef}
            >
              {panes.target ? (
                <TypeTarget
                  session={session}
                  result={result}
                  exerciseIndex={exerciseIndex}
                  onReview={onReview}
                  onDictationLevel={(n) => void onDictationLevel(n)}
                />
              ) : null}
              {panes.target && panes.study ? (
                <div
                  className="ws-split-side"
                  onPointerDown={(e) => {
                    e.preventDefault();
                    drag.current = "tt";
                    document.body.classList.add("is-resizing");
                  }}
                />
              ) : null}
              {panes.study ? (
                <StudyPanel
                  study={session.steps[exerciseIndex]?.study ?? null}
                  getCode={() => codeRef.current}
                />
              ) : null}
            </div>
        ) : null}
      </div>

      {panes.term ? (
      <div
        className="ws-split-row"
        onPointerDown={(e) => {
          e.preventDefault();
          drag.current = "term";
          document.body.classList.add("is-resizing");
        }}
      />
      ) : null}

      {panes.term ? (
      <div className="ws-term" style={{ height: layout.term }}>
        <Terminal
          stdout={result?.stdout ?? ""}
          stderr={result?.stderr ?? ""}
          exitCode={hasRun && result ? result.exit_code : null}
          ran={hasRun}
          running={running}
          onRun={onRun}
          language={session.language ?? "python"}
        />
      </div>
      ) : null}

    </div>
  );
}

