#!/bin/bash
# Stop the Code Coach servers started by launch-mac.sh (the Dock icon).
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PORTS_FILE="$ROOT/logs/mac-ports"
[[ -f "$PORTS_FILE" ]] || { echo "Code Coach is not running (no logs/mac-ports)."; exit 0; }
read -r UI_PORT API_PORT <"$PORTS_FILE"
for p in "$UI_PORT" "$API_PORT"; do
  pids=$(lsof -nP -tiTCP:"$p" -sTCP:LISTEN 2>/dev/null)
  [[ -n "$pids" ]] && kill $pids && echo "stopped :$p"
done
rm -f "$PORTS_FILE"
