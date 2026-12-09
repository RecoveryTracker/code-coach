#!/bin/bash
# Code Coach launcher for macOS: what "Code Coach.app" (the Dock icon) runs. The Mac twin of launch.ps1.
#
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
