#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_ID="vondera-companion-team"
ICON_SRC="$PROJECT_DIR/assets/vondera-dock-widget.png"
FONTS_SRC="$PROJECT_DIR/assets/fonts"
RUNNER="$PROJECT_DIR/run_widget.sh"

NO_AUTOSTART=0
NO_PLANK=0
for arg in "$@"; do
  case "$arg" in
    --no-autostart) NO_AUTOSTART=1 ;;
    --no-plank)     NO_PLANK=1 ;;
  esac
done

chmod +x "$RUNNER" "$PROJECT_DIR/src/vondera_float.py" "$PROJECT_DIR/src/build_widget.py"

echo "==> [1/5] Building Vondera Companion widget HTML..."
if [ ! -f "$PROJECT_DIR/dist/Vondera_Companion.html" ]; then
  python3 "$PROJECT_DIR/src/build_widget.py"
fi

echo "==> [2/5] Installing bundled Vondera Saudia & Noto Arabic fonts..."
FONT_DEST="$HOME/.local/share/fonts/vondera-companion"
mkdir -p "$FONT_DEST"
cp -f "$FONTS_SRC"/*.ttf "$FONT_DEST/"
cp -f "$PROJECT_DIR/assets/brand"/*.woff2 "$FONT_DEST/" 2>/dev/null || true
if command -v fc-cache >/dev/null 2>&1; then
  fc-cache -f "$FONT_DEST" >/dev/null 2>&1 || true
fi

echo "==> [3/5] Installing Desktop Launcher & Icon..."
ICON_DEST="$HOME/.local/share/icons/${APP_ID}.png"
mkdir -p "$HOME/.local/share/icons" "$HOME/.local/share/applications"
cp -f "$ICON_SRC" "$ICON_DEST"

DESKTOP_FILE="$HOME/.local/share/applications/${APP_ID}.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Vondera Companion
Name[ar]=مساعد فونديرا للـ Team
Comment=Vondera Sales Playbook, Pricing & Interactive Mascot Widget
Exec="$RUNNER" --dock-toggle
Icon=$ICON_DEST
Terminal=false
StartupNotify=false
Categories=Office;
Actions=OnlyMine;Customize;AvatarMode;

[Desktop Action OnlyMine]
Name=عرض اختياراتي فقط
Exec="$RUNNER" --dock-mine

[Desktop Action Customize]
Name=تخصيص الشاشة (+)
Exec="$RUNNER" --dock-customize

[Desktop Action AvatarMode]
Name=وضع الأفاتر العائم (Vondi)
Exec="$RUNNER" --avatar-mode
EOF
chmod +x "$DESKTOP_FILE"

if command -v desktop-file-validate >/dev/null 2>&1; then
  desktop-file-validate "$DESKTOP_FILE"
fi

if [ -d "$HOME/Desktop" ]; then
  cp -f "$DESKTOP_FILE" "$HOME/Desktop/${APP_ID}.desktop"
  chmod +x "$HOME/Desktop/${APP_ID}.desktop"
fi

if [ "$NO_AUTOSTART" -eq 0 ]; then
  mkdir -p "$HOME/.config/autostart"
  cat > "$HOME/.config/autostart/${APP_ID}.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Vondera Companion (Background)
Exec="$RUNNER" --background
Icon=$ICON_DEST
Terminal=false
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF
  chmod +x "$HOME/.config/autostart/${APP_ID}.desktop"
fi

echo "==> [4/5] Checking Plank dock integration..."
if [ "$NO_PLANK" -eq 0 ] && [ -d "$HOME/.config/plank/dock1/launchers" ]; then
  DOCK_ITEM="$HOME/.config/plank/dock1/launchers/${APP_ID}.dockitem"
  cat > "$DOCK_ITEM" <<EOF
[PlankDockItemPreferences]
Launcher=file://$DESKTOP_FILE
EOF
  if command -v gsettings >/dev/null 2>&1; then
    CUR_ITEMS="$(gsettings get net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ dock-items 2>/dev/null || true)"
    if [ -n "$CUR_ITEMS" ] && [[ "$CUR_ITEMS" != *"${APP_ID}.dockitem"* ]]; then
      NEW_ITEMS="$(python3 - "$CUR_ITEMS" "${APP_ID}.dockitem" <<'PY'
import ast, sys
items = ast.literal_eval(sys.argv[1])
items.append(sys.argv[2])
print(repr(items))
PY
)"
      gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ dock-items "$NEW_ITEMS" >/dev/null 2>&1 || true
    fi
  fi
fi

echo "==> [5/5] Checking native GTK / WebKit2 runtime..."
if python3 -c "import gi; gi.require_version('Gtk', '3.0'); gi.require_version('WebKit2', '4.1')" 2>/dev/null || \
   python3 -c "import gi; gi.require_version('Gtk', '3.0'); gi.require_version('WebKit2', '4.0')" 2>/dev/null; then
  echo "    Native transparent GTK3 + WebKit2 runtime: READY"
else
  echo "    NOTE: python3-gi / WebKit2GTK not found — widget will use Browser App Mode."
  echo "    To enable native transparent Dock/Avatar mode on Ubuntu/Debian:"
  echo "      sudo apt install -y python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 gir1.2-ayatanaappindicator3-0.1"
fi

echo ""
echo "Done! Launch anytime with:"
echo "  \"$RUNNER\""
