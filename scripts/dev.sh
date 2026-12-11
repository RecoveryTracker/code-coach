#!/usr/bin/env bash
# Start Code Coach IAE: API + web UI. The macOS / Linux way in (Omarchy included).
# Ports: API_PORT (default 8765) and UI_PORT (default 5173); if the default
# API port is taken, the next free one is picked automatically.
#
# First it updates from GitHub, like the Windows and Mac launchers do: fetch
# origin/main and fast-forward to it, only on a clean main with no commits of
# its own, skipped quietly when offline (20 s limit). New requirements or web
# packages are installed, then this script starts again as the new version.
# Practice progress lives in ~/.code_coach, outside the clone, so an update
# never touches it. CODE_COACH_SKIP_UPDATE=1 starts without checking.
#
# Everything is in main(), called on the LAST line: bash reads a script as it
# runs, and the update can rewrite this very file, so nothing may be read
# from it after the update has happened.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Pull new commits from GitHub. Succeeds only if the code changed.
update_from_github() {
  command -v git >/dev/null 2>&1 || { echo "update: git not found - skipped"; return 1; }
  local branch old new count changed
  branch=$(git symbolic-ref --short -q HEAD || true)
  if [[ "$branch" != main ]]; then echo "update: on '$branch', not main - skipped"; return 1; fi
  if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "update: this copy has local edits - skipped (git stash, or git checkout -- <file>, then start again)"
    return 1
  fi
  # A time limit, so a dead network can't hang the start (timeout on Linux, perl's alarm on macOS).
  local limit=(timeout 20)
  command -v timeout >/dev/null 2>&1 || limit=(perl -e 'alarm shift; exec @ARGV' 20)
  if ! "${limit[@]}" git fetch -q origin main; then
    echo "update: fetch failed (offline?) - skipped"; return 1
  fi
  old=$(git rev-parse HEAD); new=$(git rev-parse origin/main)
  if [[ "$old" == "$new" ]]; then echo "update: up to date ($(git rev-parse --short HEAD))"; return 1; fi
  if ! git merge-base --is-ancestor HEAD origin/main; then
    echo "update: this copy has commits GitHub doesn't - skipped"; return 1
  fi
  git merge -q --ff-only origin/main || { echo "update: fast-forward failed - skipped"; return 1; }
  count=$(git rev-list --count "$old..$new")
  echo "update: ${old:0:7} -> ${new:0:7} ($count new commits)"
  changed=$(git diff --name-only "$old" "$new")
  if grep -qE '^(requirements\.txt|pyproject\.toml)$' <<<"$changed" && [[ -x .venv/bin/python ]]; then
    echo "update: Python packages changed - installing"
    .venv/bin/python -m pip install -q -r requirements.txt
  fi
  if grep -qE '^web/package(-lock)?\.json$' <<<"$changed" && [[ -d web/node_modules ]]; then
    echo "update: web packages changed - installing"
    (cd web && npm install --no-audit --no-fund)
  fi
  return 0
}

port_free() {
  ! lsof -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1
}

main() {
  cd "$ROOT"

  if [[ -z "${CODE_COACH_SKIP_UPDATE:-}" ]] && update_from_github; then
    # Start again as the version just pulled (it skips the check).
    CODE_COACH_SKIP_UPDATE=1 exec bash "$ROOT/scripts/dev.sh" "$@"
  fi

  if [[ ! -d .venv ]]; then
    python3 -m venv .venv
    # shellcheck disable=SC1091
    source .venv/bin/activate
    pip install -r requirements.txt
  else
    # shellcheck disable=SC1091
    source .venv/bin/activate
  fi

  if [[ ! -d web/node_modules ]]; then
    (cd web && npm install)
  fi

  API_PORT="${API_PORT:-8765}"
  UI_PORT="${UI_PORT:-5173}"

  # Pick the next free API port if the default is busy (e.g. another instance).
  if ! port_free "$API_PORT"; then
    for p in $(seq "$API_PORT" $((API_PORT + 20))); do
      if port_free "$p"; then API_PORT="$p"; break; fi
    done
  fi

  cleanup() {
    jobs -p | xargs -r kill 2>/dev/null || true
  }
  trap cleanup EXIT INT TERM

  echo "API  → http://127.0.0.1:${API_PORT}"
  echo "UI   → http://localhost:${UI_PORT} (Vite bumps to the next port if busy)"
  echo ""

  uvicorn code_coach.api.server:app --reload --host 127.0.0.1 --port "$API_PORT" &
  (cd web && VITE_API_PORT="$API_PORT" VITE_UI_PORT="$UI_PORT" npm run dev) &
  wait
}

main "$@"; exit
