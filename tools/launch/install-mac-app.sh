#!/bin/bash
# Build "Code Coach.app" in ~/Applications and pin it to the Dock. The Mac twin of install-shortcut.ps1.
# The app carries a copy of launch-mac.sh, so re-run this after editing that file or moving the repo.
# Usage: tools/launch/install-mac-app.sh [--no-dock]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
APP="$HOME/Applications/Code Coach.app"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

chmod +x "$HERE/launch-mac.sh" "$HERE/stop-mac.sh"

echo "Drawing the icon (same mark as make_icon.py; takes ~1 min)..."
PY="$ROOT/.venv/bin/python"; [[ -x "$PY" ]] || PY=python3
"$PY" - "$HERE" "$WORK/icon_1024.png" <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
from make_icon import render, png
# macOS icon grid: the artwork is 824 px inside a 1024 px canvas.
FULL, ART = 1024, 824
art = render(ART)
off = (FULL - ART) // 2
canvas = bytearray(FULL * FULL * 4)
for y in range(ART):
    row = art[y * ART * 4:(y + 1) * ART * 4]
    start = ((y + off) * FULL + off) * 4
    canvas[start:start + ART * 4] = row
open(sys.argv[2], "wb").write(png(FULL, bytes(canvas)))
EOF

ICONSET="$WORK/AppIcon.iconset"
mkdir "$ICONSET"
for s in 16 32 128 256 512; do
  sips -z $s $s "$WORK/icon_1024.png" --out "$ICONSET/icon_${s}x${s}.png" >/dev/null
  d=$((s * 2))
  sips -z $d $d "$WORK/icon_1024.png" --out "$ICONSET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o "$WORK/AppIcon.icns"

echo "Building $APP"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$WORK/AppIcon.icns" "$APP/Contents/Resources/AppIcon.icns"
# The launcher lives inside the bundle (macOS privacy rules stop an app from running a script out of
# ~/Documents before it has been allowed in); the first click asks once for access to Documents.
cp "$HERE/launch-mac.sh" "$APP/Contents/Resources/launch-mac.sh"
cat >"$APP/Contents/MacOS/CodeCoach" <<EOF
#!/bin/bash
export CODE_COACH_ROOT="$ROOT"
exec /bin/bash "\$(dirname "\$0")/../Resources/launch-mac.sh"
EOF
chmod +x "$APP/Contents/MacOS/CodeCoach"
cat >"$APP/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key><string>Code Coach</string>
  <key>CFBundleDisplayName</key><string>Code Coach</string>
  <key>CFBundleIdentifier</key><string>local.codecoach.launcher</string>
  <key>CFBundleExecutable</key><string>CodeCoach</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>LSUIElement</key><true/>
</dict>
</plist>
EOF
codesign --force --deep -s - "$APP" >/dev/null 2>&1 || true   # ad-hoc sign so macOS can remember the permission
touch "$APP"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP" || true

if [[ "${1:-}" != "--no-dock" ]]; then
  if defaults read com.apple.dock persistent-apps 2>/dev/null | grep -q "Code%20Coach.app"; then
    echo "Already in the Dock."
  else
    echo "Adding to the Dock"
    defaults write com.apple.dock persistent-apps -array-add \
      "<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>file://${APP// /%20}/</string><key>_CFURLStringType</key><integer>15</integer></dict></dict></dict>"
    killall Dock
  fi
fi
echo "Done. Click Code Coach in the Dock."
