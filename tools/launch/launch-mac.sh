#!/bin/bash
# Code Coach launcher for macOS: what "Code Coach.app" (the Dock icon) runs. The Mac twin of launch.ps1.
#
# 0. Updates from GitHub: fetches origin/main and fast-forwards to it (only on a clean main with no
#    unpushed commits; skipped quietly when offline). New requirements / package.json get installed,
#    servers this launcher started are restarted, the app bundle's copy of this script is refreshed,
#    and a notification says how many changes came in. Practice progress (.data/) is gitignored, so an
#    update never touches it. Set CODE_COACH_SKIP_UPDATE=1 to launch without checking.
# 1. If Code Coach is already up (the UI answers /api/health through its proxy), just opens it.
# 2. Otherwise starts the API (prefers 127.0.0.1:8765) and the UI (Vite dev server, prefers :5173) as
#    background processes detached from any terminal, so they keep running after the app icon quits.
#    If a preferred port is taken by something else, the next free one is used. Logs go to logs/api.log
#    and logs/ui.log (previous run kept as *.prev); the ports chosen are remembered in logs/mac-ports.
# 3. Waits until the UI answers (up to ~60 s), then opens Code Coach in its own Chrome app window
#    (no tabs, no address bar); the default browser if Chrome is missing.
#
# Stop it with tools/launch/stop-mac.sh.

# The app bundle runs a copy of this file, so it is told where the repo is.
ROOT="${CODE_COACH_ROOT:-$(cd "$(dirname "$0")/../.." && pwd)}"
LOGS="$ROOT/logs"
mkdir -p "$LOGS"
exec >>"$LOGS/launcher.log" 2>&1
echo "=== $(date) launch"

# Apps started from the Dock get a bare PATH; add the usual Node / Homebrew locations.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export PYTHONUNBUFFERED=1 NO_COLOR=1

PORTS_FILE="$LOGS/mac-ports"

healthy() { # $1 = UI port: true if the UI is up and its /api proxy reaches a live API
  curl -sf --max-time 2 "http://127.0.0.1:$1/api/health" | grep -q '"ok":true'
}
port_free() { ! lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1; }
free_port_from() { local p=$1; while ! port_free "$p"; do p=$((p + 1)); done; echo "$p"; }

open_window() {
  local url="http://localhost:$1"
  echo "opening $url"
  if [[ -d "/Applications/Google Chrome.app" ]]; then
    open -na "Google Chrome" --args --app="$url"
  else
    open "$url"
  fi
}

notify() { osascript -e "display notification \"$1\" with title \"Code Coach\"" >/dev/null 2>&1; }

# Pull new commits from GitHub. Returns 0 only if the code changed.
update_from_github() {
  cd "$ROOT" || return 1
  local branch old new count changed
  branch=$(git symbolic-ref --short -q HEAD)
  if [[ "$branch" != main ]]; then echo "update: on '$branch', not main - skipped"; return 1; fi
  if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "update: tracked files have local edits - skipped"; return 1
  fi
  # perl alarm = a timeout, so a dead network can't hang the launch.
  if ! perl -e 'alarm shift; exec @ARGV' 20 git fetch -q origin main; then
    echo "update: fetch failed (offline?) - skipped"; return 1
  fi
  old=$(git rev-parse HEAD); new=$(git rev-parse origin/main)
  if [[ "$old" == "$new" ]]; then echo "update: up to date ($(git rev-parse --short HEAD))"; return 1; fi
  if ! git merge-base --is-ancestor HEAD origin/main; then
    echo "update: this clone has commits GitHub doesn't - skipped"; return 1
  fi
  git merge -q --ff-only origin/main || { echo "update: fast-forward failed - skipped"; return 1; }
  count=$(git rev-list --count "$old..$new")
  echo "update: ${old:0:7} -> ${new:0:7} ($count commits)"
  changed=$(git diff --name-only "$old" "$new")
  if grep -qE '^(requirements\.txt|pyproject\.toml)$' <<<"$changed" && [[ -x .venv/bin/python ]]; then
    echo "update: Python packages changed - installing"
    .venv/bin/python -m pip install -q -r requirements.txt
  fi
  if grep -qE '^web/package(-lock)?\.json$' <<<"$changed" && [[ -d web/node_modules ]]; then
    echo "update: web packages changed - installing"
    (cd web && npm install --no-audit --no-fund)
  fi
  notify "Updated to the latest version ($count new change$([[ $count == 1 ]] || echo s))."
  return 0
}

UPDATED="${CODE_COACH_UPDATED:-}"
if [[ -z "${CODE_COACH_SKIP_UPDATE:-}" ]] && update_from_github; then UPDATED=1; fi

# Running from inside Code Coach.app? Keep the bundle's copy of this script in step with the repo's,
# then hand over to the new copy (it skips the update check and carries on from here).
BUNDLE="$(cd "$(dirname "$0")/../.." 2>/dev/null && pwd)"
REPO_COPY="$ROOT/tools/launch/launch-mac.sh"
# cmp exits 1 only for a real difference; 2 (e.g. macOS refusing the read) means "leave it alone".
# CODE_COACH_REFRESHED stops a second hand-over, so this can never loop.
if [[ "$BUNDLE" == *.app && -f "$REPO_COPY" && -z "${CODE_COACH_REFRESHED:-}" ]]; then
  cmp -s "$0" "$REPO_COPY"; rc=$?
  if [[ $rc == 1 ]]; then
    echo "refreshing the app's copy of launch-mac.sh"
    if cp "$REPO_COPY" "$0.new" 2>/dev/null && mv -f "$0.new" "$0"; then
      codesign --force --deep -s - "$BUNDLE" >/dev/null 2>&1
      CODE_COACH_REFRESHED=1 CODE_COACH_SKIP_UPDATE=1 CODE_COACH_UPDATED="$UPDATED" exec /bin/bash "$0"
    fi
    rm -f "$0.new"
    echo "could not refresh the app's copy (re-run tools/launch/install-mac-app.sh); carrying on"
  elif [[ $rc != 0 ]]; then
    echo "could not compare with the repo's launch-mac.sh; carrying on"
  fi
fi

# New code while our servers are up: restart them so it takes effect.
if [[ -n "$UPDATED" && -f "$PORTS_FILE" ]]; then
  echo "restarting servers for the update"
  read -r OLD_UI OLD_API <"$PORTS_FILE"
  # Same as stop-mac.sh, inline so the app needn't read another file from the repo.
  for p in "$OLD_UI" "$OLD_API"; do
    pids=$(lsof -nP -tiTCP:"$p" -sTCP:LISTEN 2>/dev/null)
    [[ -n "$pids" ]] && kill $pids && echo "stopped :$p"
  done
  rm -f "$PORTS_FILE"
  for _ in $(seq 1 20); do port_free "$OLD_UI" && port_free "$OLD_API" && break; sleep 0.5; done
fi

# Already running?
if [[ -f "$PORTS_FILE" ]]; then
  read -r UI_PORT API_PORT <"$PORTS_FILE"
  if [[ -n "$UI_PORT" ]] && healthy "$UI_PORT"; then
    open_window "$UI_PORT"
    exit 0
  fi
fi
if healthy 5173; then open_window 5173; exit 0; fi

# Not running: first-time setup if the local-only folders are missing.
cd "$ROOT"
if [[ ! -x .venv/bin/python ]]; then
  echo "creating .venv"
  python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt
fi
if [[ ! -d web/node_modules ]]; then
  echo "npm install"
  (cd web && npm install --no-audit --no-fund)
fi

API_PORT=$(free_port_from 8765)
UI_PORT=$(free_port_from 5173)
echo "$UI_PORT $API_PORT" >"$PORTS_FILE"
echo "starting API :$API_PORT, UI :$UI_PORT"

for f in api ui; do [[ -f "$LOGS/$f.log" ]] && mv -f "$LOGS/$f.log" "$LOGS/$f.log.prev"; done

nohup .venv/bin/python -m uvicorn code_coach.api.server:app --no-use-colors \
  --host 127.0.0.1 --port "$API_PORT" >"$LOGS/api.log" 2>&1 </dev/null &
(cd web && exec env VITE_API_PORT="$API_PORT" VITE_UI_PORT="$UI_PORT" \
  nohup npx vite --strictPort >"$LOGS/ui.log" 2>&1 </dev/null) &

for _ in $(seq 1 60); do
  if healthy "$UI_PORT"; then open_window "$UI_PORT"; exit 0; fi
  sleep 1
done

echo "LAUNCHER ERROR: Code Coach did not come up within 60 s; see logs/api.log and logs/ui.log"
osascript -e 'display alert "Code Coach did not start" message "See logs/api.log and logs/ui.log in the code-coach folder."' >/dev/null
exit 1
