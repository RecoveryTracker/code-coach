/**
 * Your game: pick a starter, then keep changing it. Mod cards say what should be true of the game; you write the
 * code, and Check plays your program to see (code_coach/yourgame). Rules in lib/yourgame.ts.
 *
 * The game runs in a sandboxed frame with the Canvas harness, as Canvas's preview does. Momentum `yourgame_mod` is
 * paid when a mod goes in for the first time, unless you were shown how.
 */

import { useCallback, useEffect, useRef, useState } from "react";

import {
  askYourGame,
  checkYourGame,
  dealYourGame,
  fetchYourGame,
  keepYourIdea,
  pickYourGame,
  renameYourGame,
  restoreYourGame,
  saveYourGame,
} from "../api";
import { fileName, gameFile, previewPage } from "../lib/gamePage";
import { award } from "../lib/momentum";
import {
  doneLine,
  editWords,
  errorWords,
  growthLine,
  helpLabel,
  keepChosen,
  levelDots,
  levelWords,
  type GameVerdict,
  type MyGame,
  type YourGameState,
} from "../lib/yourgame";
import { EditorPane } from "./EditorPane";
import "../styles/canvas.css";
import "../styles/yourgame.css";

const SAVE_MS = 700;
const MAX_LINES = 100;
const words = (e: unknown) => errorWords(e instanceof Error ? e.message : String(e));

export default function YourGame() {
  const [state, setState] = useState<YourGameState | null>(null);
  const [harness, setHarness] = useState("");
  const [picking, setPicking] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    fetchYourGame()
      .then((got) => {
        if (!alive) return;
        setState(got);
        setHarness(got.harness);
      })
      .catch((e: unknown) => setError(words(e)));
    return () => {
      alive = false;
    };
  }, []);

  if (error) return <div className="yg-page"><p className="yg-bad">{error}</p></div>;
  if (!state) return <div className="yg-page"><p>Loading…</p></div>;

  const pick = async (id: string) => {
    try {
      setState(await pickYourGame(id));
      setPicking(false);
    } catch (e) {
      setError(words(e));
    }
  };
  if (!state.game || picking) {
    return <Pick state={state} harness={harness} onPick={pick} onBack={state.game ? () => setPicking(false) : undefined} />;
  }
  return (
    <Workshop key={state.game.starter} game={state.game} harness={harness} onState={setState} onSwitch={() => setPicking(true)} />
  );
}

/** Three real games, running: play each one, then choose. */
function Pick({
  state,
  harness,
  onPick,
  onBack,
}: {
  state: YourGameState;
  harness: string;
  onPick: (id: string) => void;
  onBack?: () => void;
}) {
  return (
    <div className="yg-page">
      <header className="yg-pick-head">
        <h2>Pick your starter</h2>
        <p>
          One small game, and it&apos;s yours from here on. You&apos;ll change it one mod at a time, in JavaScript, until
          nobody else has one like it. They&apos;re all running: click one to play it.
        </p>
        {onBack ? <button type="button" className="ws-btn" onClick={onBack}>Back to my game</button> : null}
      </header>
      <div className="yg-starters">
        {state.starters.map((s) => (
          <section key={s.id} aria-label={s.name}>
            <iframe
              className="yg-demo"
              title={`Play ${s.name}`}
              sandbox="allow-scripts"
              srcDoc={previewPage(harness, s.code, "", false)}
            />
            <h3>{s.name}</h3>
            <p>{s.blurb}</p>
            <p className="yg-soft">{s.controls}</p>
            {s.mine ? <p className="yg-soft">Yours: {s.mine}, {s.stage}, {s.mods} mods</p> : null}
            <button type="button" className="ws-btn primary" onClick={() => onPick(s.id)}>
              {s.mine ? "Carry on" : `Start with ${s.name}`}
            </button>
          </section>
        ))}
      </div>
    </div>
  );
}

type Line = { tone: string; text: string };

function Workshop({
  game,
  harness,
  onState,
  onSwitch,
}: {
  game: MyGame;
  harness: string;
  onState: (s: YourGameState) => void;
  onSwitch: () => void;
}) {
  const [code, setCode] = useState(game.code);
  const [revision, setRevision] = useState(0);
  const [page, setPage] = useState(() => previewPage(harness, game.code));
  const [runs, setRuns] = useState(0);
  const [lines, setLines] = useState<Line[]>([]);
  const [chosen, setChosen] = useState("");
  const [busy, setBusy] = useState(false);
  const [said, setSaid] = useState<{ good: boolean; text: string } | null>(null);
  const [idea, setIdea] = useState<string | null>(null);
  const [name, setName] = useState(game.name);
  const frame = useRef<HTMLIFrameElement>(null);
  const codeRef = useRef(code);
  codeRef.current = code;

  // Saved a moment after you stop typing, and at once when you leave.
  const savedRef = useRef(game.code);
  const flush = useCallback(() => {
    if (savedRef.current === codeRef.current) return Promise.resolve();
    const sending = codeRef.current;
    return saveYourGame(game.starter, sending)
      .then(() => {
        savedRef.current = sending;
      })
      .catch(() => setSaid({ good: false, text: "Your code could not be saved. Is the API running?" }));
  }, [game.starter]);
  useEffect(() => {
    const timer = window.setTimeout(() => void flush(), SAVE_MS);
    return () => window.clearTimeout(timer);
  }, [code, flush]);
  useEffect(() => {
    const leave = () => void flush();
    window.addEventListener("pagehide", leave);
    return () => {
      window.removeEventListener("pagehide", leave);
      leave();
    };
  }, [flush]);

  useEffect(() => {
    const onMessage = (event: MessageEvent) => {
      if (event.source !== frame.current?.contentWindow) return;
      const d = event.data as { cc?: boolean; type?: string; level?: string; text?: string; message?: string; line?: number };
      if (!d?.cc || (d.type !== "log" && d.type !== "error")) return;
      const line = d.type === "log"
        ? { tone: d.level ?? "log", text: String(d.text ?? "") }
        : { tone: "error", text: (d.line ? `Line ${d.line}: ` : "") + String(d.message ?? "error") };
      setLines((was) => (was.length >= MAX_LINES ? was : [...was, line]));
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, []);

  const run = useCallback((source?: string) => {
    setLines([]);
    setPage(previewPage(harness, source ?? codeRef.current));
    setRuns((n) => n + 1);
  }, [harness]);

  /** Put other code in the editor (an older version). */
  const load = (next: string) => {
    savedRef.current = next;
    setCode(next);
    setRevision((r) => r + 1);
    run(next);
  };

  const card = game.hand.find((c) => c.id === keepChosen(game.hand, chosen)) ?? null;

  const act = async (what: () => Promise<void>) => {
    if (busy) return;
    setBusy(true);
    setSaid(null);
    try {
      await what();
    } catch (e) {
      setSaid({ good: false, text: words(e) });
    } finally {
      setBusy(false);
    }
  };

  const settle = (got: GameVerdict, id: string, title: string) => {
    savedRef.current = got.state.game?.starter === game.starter ? got.state.game.code : savedRef.current;
    if (got.new && got.pays) award("yourgame_mod", `${game.starter}:${id}`);
    onState(got.state);
    if (!got.passed || !got.state.game) {
      setSaid({ good: false, text: got.message });
      return;
    }
    setSaid({ good: true, text: doneLine(title, game.stage, got.state.game) });
    setChosen("");
    run();
  };

  const check = () => card && act(async () => {
    settle(await checkYourGame(game.starter, card.id, codeRef.current), card.id, card.title);
  });
  const keepIdea = () => act(async () => {
    const title = (idea ?? "").trim();
    const got = await keepYourIdea(game.starter, title, codeRef.current);
    settle(got, `own:${title}`, title);
    if (got.passed) setIdea(null);
  });
  const ask = () => card && act(async () => onState(await askYourGame(card.id)));
  const deal = () => act(async () => {
    onState(await dealYourGame());
    setChosen("");
  });
  const goBack = (n: number) => act(async () => {
    await flush();
    const got = await restoreYourGame(n);
    onState(got);
    if (got.game) load(got.game.code);
  });
  const rename = () => {
    if (name.trim() === game.name) return;
    void act(async () => {
      const got = await renameYourGame(name);
      onState(got);
      setName(got.game?.name ?? name);
    });
  };
  const download = () => {
    const url = URL.createObjectURL(new Blob([gameFile(game.name, codeRef.current)], { type: "text/html" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = fileName(game.name);
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  return (
    <div className="yg-page">
      <header className="yg-head">
        <div>
          <input
            className="yg-name"
            value={name}
            maxLength={40}
            aria-label="Your game's name"
            title="Click to rename it"
            onChange={(e) => setName(e.target.value)}
            onBlur={rename}
            onKeyDown={(e) => {
              if (e.key === "Enter") e.currentTarget.blur();
            }}
          />
          <p><strong className="yg-stage">{game.stage}</strong> {growthLine(game)}</p>
        </div>
        <div className="yg-head-buttons">
          <button type="button" className="ws-btn" onClick={download} title="One web page with your game in it, to keep or send to a friend">
            Save as a web page
          </button>
          <button type="button" className="ws-btn" onClick={() => void flush().then(onSwitch)}>Starters</button>
        </div>
      </header>

      <div className="yg-hand" role="group" aria-label="Mod cards">
        {game.hand.map((c) => (
          <button
            key={c.id}
            type="button"
            className={`yg-card${c.id === card?.id ? " on" : ""}`}
            aria-pressed={c.id === card?.id}
            onClick={() => {
              setChosen(c.id === card?.id ? "" : c.id);
              setSaid(null);
              setIdea(null);
            }}
          >
            <span className="yg-card-title">{c.title}</span>
            <span className="yg-dots" title={levelWords(c.level)} role="img" aria-label={levelWords(c.level)}>{levelDots(c.level)}</span>
            <span className="yg-card-goal">{c.goal}</span>
            <span className="yg-soft">{c.teaches}</span>
          </button>
        ))}
        {game.hand.length ? null : <p>You&apos;ve played every card. From here on, the ideas are yours.</p>}
        <div className="yg-hand-side">
          {game.more_cards ? <button type="button" className="ws-btn" disabled={busy} onClick={() => void deal()}>Other cards</button> : null}
          <button
            type="button"
            className={`ws-btn${idea !== null ? " on" : ""}`}
            aria-pressed={idea !== null}
            onClick={() => {
              setIdea(idea === null ? "" : null);
              setChosen("");
              setSaid(null);
            }}
          >
            My own idea
          </button>
        </div>
      </div>

      {card ? (
        <div className="yg-turn">
          <button type="button" className="ws-btn primary" disabled={busy} onClick={() => void check()}>
            {busy ? "Playing it…" : `Check ${card.title}`}
          </button>
          {helpLabel(card) ? (
            <button type="button" className="ws-btn" disabled={busy} onClick={() => void ask()}>{helpLabel(card)}</button>
          ) : null}
          {card.hint ? <p><strong>Hint:</strong> {card.hint}</p> : null}
        </div>
      ) : null}
      {idea !== null ? (
        <form className="yg-turn" onSubmit={(e) => { e.preventDefault(); void keepIdea(); }}>
          <input
            value={idea}
            maxLength={60}
            placeholder="What does your mod do?"
            aria-label="What does your mod do?"
            onChange={(e) => setIdea(e.target.value)}
          />
          <button type="submit" className="ws-btn primary" disabled={busy || !idea.trim()}>{busy ? "Playing it…" : "Keep it"}</button>
          <p>Change anything you like. It counts as long as the game still runs.</p>
        </form>
      ) : null}
      {said ? <p className={`yg-said ${said.good ? "good" : "bad"}`} role="status">{said.text}</p> : null}
      {card?.edits.length ? (
        <div className="yg-way">
          <p>One way to do it. Type it in yourself; if your code has changed, put it where it fits.</p>
          {card.edits.map((e, i) => (
            <div key={i}>
              <span>{editWords(e)}</span>
              <pre className="old">{e.line}</pre>
              {e.how === "instead" ? <span>to this:</span> : null}
              <pre>{e.code}</pre>
            </div>
          ))}
        </div>
      ) : null}

      <div className="canvas-split">
        <div className="canvas-editor">
          <div className="canvas-editor-body">
            <EditorPane code={code} revision={revision} onChange={setCode} onRun={() => run()} language="javascript" fileName="game.js" />
          </div>
        </div>
        <div className="canvas-side">
          <iframe
            key={runs}
            ref={frame}
            className="canvas-frame"
            title="Your game"
            sandbox="allow-scripts"
            srcDoc={page}
          />
          <p className="canvas-tip">
            <button type="button" className="ws-btn" onClick={() => run()} title="Ctrl+Enter in the editor">Run</button>{" "}
            {game.controls}
          </p>
          {lines.length ? (
            <div className="canvas-console" aria-live="polite">
              {lines.map((l, i) => <div key={i} className={`canvas-line ${l.tone}`}>{l.text}</div>)}
            </div>
          ) : null}
        </div>
      </div>

      <details className="yg-more">
        <summary>Older versions ({game.versions.length})</summary>
        <p className="yg-soft">Going back only changes the code. Your mods still count, and what you have now is kept.</p>
        <ul>
          {game.versions.map((v) => (
            <li key={v.n}>
              <span>{v.title}</span> <span className="yg-soft">{v.day}</span>
              <button type="button" className="ws-btn" disabled={busy} onClick={() => void goBack(v.n)}>Go back to this</button>
            </li>
          ))}
        </ul>
      </details>
      <p className="yg-soft yg-names">
        Checks look for these names, so keep them: {game.names.map((n, i) => <span key={n}>{i ? ", " : ""}<code>{n}</code></span>)}.
      </p>
    </div>
  );
}
