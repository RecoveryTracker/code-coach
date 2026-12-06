/**
 * Web Lab: Hacker101-style practice for bug bounties. A deliberately vulnerable little shop (Bramble Books,
 * code_coach/weblab/site.py) runs on 127.0.0.1:8780 - its own origin, on this computer only - and each of its bugs
 * hides a flag. You break it in the browser (view source, DevTools, cookies, editing requests) or with a few lines of
 * Python, paste the flag here, and get why it worked, the fix, and how it shows up in a real HackerOne report.
 *
 * Rules in lib/weblab.ts. Momentum `weblab` is paid on a challenge's first capture.
 */

import { useCallback, useEffect, useState } from "react";

import { fetchWebLab, resetWebLabSite, startWebLab, webLabFlag, webLabHint } from "../api";
import { takeAim } from "../lastKeys";
import { award } from "../lib/momentum";
import {
  cleanFlag,
  groupBySkill,
  hintButton,
  levelLabel,
  nextUp,
  progressLine,
  startUrl,
  type WebLabChallenge,
  type WebLabOverview,
} from "../lib/weblab";
import "../styles/weblab.css";

export default function WebLab() {
  const [data, setData] = useState<WebLabOverview | null>(null);
  const [error, setError] = useState("");
  const [open, setOpen] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);
  const [labNote, setLabNote] = useState("");

  const load = useCallback(() => {
    fetchWebLab()
      .then((d) => {
        setData(d);
        setError("");
        // A quest's Go names a challenge (one-shot); else the one you had open, else the next unsolved.
        const aimed = takeAim("weblab");
        const hit = d.challenges.some((c) => c.id === aimed) ? aimed : null;
        setOpen((o) => hit ?? o ?? nextUp(d.challenges));
      })
      .catch(() => setError("Could not reach the app - is the API running?"));
  }, []);

  useEffect(load, [load]);

  const replace = (c: WebLabChallenge) =>
    setData((d) => (d ? { ...d, challenges: d.challenges.map((x) => (x.id === c.id ? c : x)),
      solved: d.challenges.filter((x) => (x.id === c.id ? c.solved : x.solved)).length } : d));

  /** Make sure the shop is up, then open `path` on it in a new tab. */
  const openLab = async (path = "/") => {
    if (!data) return;
    setStarting(true);
    setLabNote("");
    // Open the tab first (inside the click, so no pop-up blocker), then point it at the lab once it answers.
    const tab = window.open("about:blank", "_blank");
    try {
      const r = await startWebLab();
      if (!r.ok) {
        tab?.close();
        setLabNote(r.error || "The lab did not start.");
      } else {
        if (tab) tab.location.href = startUrl(r.url, path);
        else setLabNote(`Open ${startUrl(r.url, path)} in a new tab.`);
        setData((d) => (d ? { ...d, running: true } : d));
      }
    } catch {
      tab?.close();
      setLabNote("Could not reach the app - is the API running?");
    } finally {
      setStarting(false);
    }
  };

  const resetShop = async () => {
    try {
      const r = await resetWebLabSite();
      setLabNote(r.ok ? "The shop is back as it started (posted reviews are gone). Your flags are kept." :
        "The lab is not running, so there was nothing to reset.");
    } catch {
      setLabNote("Could not reach the app - is the API running?");
    }
  };

  if (error) return <div className="wl-page"><p className="wl-note bad">{error}</p></div>;
  if (!data) return <div className="wl-page"><p className="wl-note">Loading the lab…</p></div>;

  const groups = groupBySkill(data.skills, data.challenges);

  return (
    <div className="wl-page">
      <header className="wl-head">
        <div>
          <h2>Web Lab</h2>
          <p className="wl-sub">
            Break a practice web shop the way bug bounty hunters do. Each bug hides a flag like{" "}
            <code>FLAG{"{"}…{"}"}</code>. Everything runs on this computer only - the shop is made to be attacked, so
            go ahead.
          </p>
          <p className="wl-sub">
            A warm-up, not a replacement: when these feel easy, move on to Hacker101&apos;s free CTF and videos
            (hacker101.com), then real programs on HackerOne.
          </p>
        </div>
        <div className="wl-progress" data-testid="wl-progress">
          {progressLine(data.solved, data.challenges.length)}
        </div>
      </header>

      <section className="wl-lab" aria-label="The practice shop">
        <div>
          <strong>Bramble Books</strong>{" "}
          <span className={data.running ? "wl-up" : "wl-down"}>{data.running ? "running" : "not started"}</span>
          <div className="wl-url">
            <code>{data.url}</code>
          </div>
        </div>
        <div className="wl-lab-actions">
          <button type="button" className="ws-btn primary" onClick={() => void openLab("/")} disabled={starting}>
            {starting ? "Starting…" : "Open the shop"}
          </button>
          <button type="button" className="ws-btn" onClick={() => void resetShop()} title="Clear posted reviews">
            Reset the shop
          </button>
        </div>
        {labNote ? <p className="wl-note">{labNote}</p> : null}
      </section>

      <details className="wl-toolkit">
        <summary>Your toolkit (DevTools, the Console, Python)</summary>
        <ul>
          <li><b>View source</b>: Ctrl+U shows exactly what the server sent, comments and hidden inputs included.</li>
          <li><b>DevTools</b>: F12. <i>Elements</i> to see and edit the page, <i>Network</i> to see every request and its
            headers (reload with it open), <i>Sources</i> for scripts (the {"{}"} button pretty-prints minified code),
            <i> Application</i> (Chrome) / <i>Storage</i> (Firefox) for cookies.</li>
          <li><b>The Console</b> sends requests as the page: <code>fetch("/path", {"{"}method: "POST", body: new
            URLSearchParams({"{"}a: 1{"}"}){"}"})</code>; <code>atob("...")</code> decodes base64,{" "}
            <code>btoa("...")</code> encodes it.</li>
          <li><b>Firefox</b>: in Network, right-click a request &gt; <i>Edit and Resend</i> changes anything before it
            goes. <b>Chrome</b>: right-click &gt; Copy &gt; Copy as fetch, paste in the Console, edit, run.</li>
          <li><b>Python</b> for repeating things: <code>import urllib.request; print(urllib.request.urlopen(
            "{data.url}/robots.txt").read().decode())</code></li>
          <li>Only ever attack sites you have permission to: this lab, CTFs, and programs whose scope says so.</li>
        </ul>
      </details>

      {groups.map((g) => (
        <section key={g.id} className="wl-group" aria-label={g.name}>
          <h3>{g.name}</h3>
          {g.challenges.map((c) => (
            <ChallengeCard
              key={c.id}
              c={c}
              url={data.url}
              open={open === c.id}
              onToggle={() => setOpen((o) => (o === c.id ? null : c.id))}
              onOpenLab={(path) => void openLab(path)}
              onChange={replace}
            />
          ))}
        </section>
      ))}
    </div>
  );
}

function ChallengeCard({
  c,
  url,
  open,
  onToggle,
  onOpenLab,
  onChange,
}: {
  c: WebLabChallenge;
  url: string;
  open: boolean;
  onToggle: () => void;
  onOpenLab: (path: string) => void;
  onChange: (c: WebLabChallenge) => void;
}) {
  const [flag, setFlag] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  const [justSolved, setJustSolved] = useState(false);
  const hint = hintButton(c.hints.length, c.hints_total);

  const submit = async () => {
    const given = cleanFlag(flag);
    if (!given || busy) return;
    setBusy(true);
    setNote("");
    try {
      const r = await webLabFlag(c.id, given);
      if (r.right) {
        setJustSolved(true);
        setFlag("");
        if (r.first) award("weblab", c.id);
      } else {
        setNote(r.note);
      }
      onChange(r.challenge);
    } catch {
      setNote("Could not reach the app - is the API running?");
    } finally {
      setBusy(false);
    }
  };

  const more = async () => {
    try {
      onChange(await webLabHint(c.id));
    } catch {
      setNote("Could not reach the app - is the API running?");
    }
  };

  return (
    <article className={`wl-card${c.solved ? " solved" : ""}`} data-testid={`wl-${c.id}`}>
      <button type="button" className="wl-card-head" aria-expanded={open} onClick={onToggle}>
        <span className="wl-mark" aria-hidden="true">{c.solved ? "⚑" : "○"}</span>
        <span className="wl-title">{c.title}</span>
        <span className="wl-level" title={levelLabel(c.level)}>
          {"●".repeat(c.level)}
          <span className="wl-level-off">{"●".repeat(3 - c.level)}</span>
          <span className="wl-sr"> level {c.level}: {levelLabel(c.level)}</span>
        </span>
        {c.solved ? <span className="wl-sr"> (flag found)</span> : null}
      </button>

      {open ? (
        <div className="wl-card-body">
          <p>{c.brief}</p>
          <p className="wl-start">
            Start at{" "}
            <a
              href={startUrl(url, c.start)}
              target="_blank"
              rel="noreferrer"
              onClick={(e) => {
                e.preventDefault();
                onOpenLab(c.start);
              }}
            >
              <code>{c.start}</code>
            </a>
          </p>

          {c.hints.length ? (
            <ol className="wl-hints">
              {c.hints.map((h, i) => (
                <li key={i}>{h}</li>
              ))}
            </ol>
          ) : null}
          {hint && !c.solved ? (
            <button type="button" className="ws-btn" onClick={() => void more()}>
              {hint}
            </button>
          ) : null}

          {!c.solved ? (
            <form
              className="wl-flag"
              onSubmit={(e) => {
                e.preventDefault();
                void submit();
              }}
            >
              <input
                value={flag}
                onChange={(e) => setFlag(e.target.value)}
                placeholder="FLAG{...}"
                aria-label={`The flag for ${c.title}`}
                spellCheck={false}
                autoComplete="off"
              />
              <button type="submit" className="ws-btn primary" disabled={busy || !flag.trim()}>
                Check
              </button>
            </form>
          ) : null}
          {note ? <p className="wl-note bad" role="status">{note}</p> : null}

          {c.solved ? (
            <div className="wl-solved" role={justSolved ? "status" : undefined}>
              <p className="wl-got">
                {justSolved ? "Flag captured!" : `Flag found ${c.solved_on}.`}
              </p>
              <h4>Why it worked</h4>
              <p>{c.why}</p>
              <h4>The fix</h4>
              <p>{c.fix}</p>
              <h4>On HackerOne</h4>
              <p>{c.h1}</p>
            </div>
          ) : null}
        </div>
      ) : null}
    </article>
  );
}
