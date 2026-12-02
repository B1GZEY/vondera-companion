#!/usr/bin/env bash
set -euo pipefail

APP_ID="vondera-companion-team"

echo "==> Removing Vondera Companion Team launchers & icons..."
rm -f "$HOME/.local/share/applications/${APP_ID}.desktop"
rm -f "$HOME/Desktop/${APP_ID}.desktop"
rm -f "$HOME/.config/autostart/${APP_ID}.desktop"
rm -f "$HOME/.local/share/icons/${APP_ID}.png"
rm -rf "$HOME/.local/share/fonts/vondera-companion"

if [ -f "$HOME/.config/plank/dock1/launchers/${APP_ID}.dockitem" ]; then
  rm -f "$HOME/.config/plank/dock1/launchers/${APP_ID}.dockitem"
  if command -v gsettings >/dev/null 2>&1; then
    CUR_ITEMS="$(gsettings get net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ dock-items 2>/dev/null || true)"
    if [ -n "$CUR_ITEMS" ]; then
      NEW_ITEMS="$(python3 - "$CUR_ITEMS" "${APP_ID}.dockitem" <<'PY'
import ast, sys
items = [x for x in ast.literal_eval(sys.argv[1]) if x != sys.argv[2]]
print(repr(items))
PY
)"
      gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ dock-items "$NEW_ITEMS" >/dev/null 2>&1 || true
    fi
  fi
fi

if [ "${1:-}" = "--purge-config" ]; then
  rm -rf "$HOME/.config/vondera-companion"
  echo "==> Purged ~/.config/vondera-companion"
fi

echo "==> Uninstall complete."
