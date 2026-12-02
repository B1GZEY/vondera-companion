#!/usr/bin/env python3
"""
Vondera Companion Floating & Dock Widget (Portable Team Edition)
Works natively on Linux (GTK3 + WebKit2 4.1/4.0 + Plank/Desktop Dock) and falls back
cleanly to Chrome/Edge/Browser --app window on Windows, macOS, or minimal desktops.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import webbrowser

# Keep memory low & avoid GPU compositor artifacts across Mesa/Nvidia/Wayland-X11
os.environ.setdefault("WEBKIT_DISABLE_DMABUF_RENDERER", "1")
os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE", "1")

APP_DIR = Path(__file__).resolve().parent.parent
HTML_FILE = APP_DIR / "dist" / "Vondera_Companion.html"
ICON_FILE = APP_DIR / "assets" / "vondera-dock-widget.png"
TEAM_PACK_FILE = APP_DIR / "config" / "team_pack.json"

CONF_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "vondera-companion"
CONF_FILE = CONF_DIR / "config.json"
WEBKIT_DATA_DIR = CONF_DIR / "webkit-data"

RUNTIME_DIR = Path(os.environ.get("XDG_RUNTIME_DIR", tempfile.gettempdir()))
UID_TAG = str(os.getuid()) if hasattr(os, "getuid") else "user"
SOCK_PATH = RUNTIME_DIR / f"vondera-companion-{UID_TAG}.sock"

MODES = {
    "dock": (460, 640),
    "avatar": (256, 236),
    "pill": (245, 58),
    "compact": (420, 600),
    "wide": (860, 640),
}
AVATAR_MOUNTS = {
    "sm": (284, 252),
    "md": (312, 276),
    "lg": (352, 312),
    "small": (284, 252),
    "medium": (312, 276),
    "large": (352, 312),
}


def ensure_built_html() -> Path:
    if HTML_FILE.is_file():
        return HTML_FILE
    builder = APP_DIR / "src" / "build_widget.py"
    if builder.is_file():
        subprocess.run([sys.executable, str(builder)], check=True)
    if not HTML_FILE.is_file():
        raise FileNotFoundError(f"Could not find or build {HTML_FILE}")
    return HTML_FILE


def load_config() -> dict:
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    default_prefs = None
    if TEAM_PACK_FILE.is_file():
        try:
            default_prefs = json.loads(TEAM_PACK_FILE.read_text(encoding="utf-8"))
        except Exception:
            default_prefs = None

    cfg = {
        "mode": "dock",
        "pinned": True,
        "opacity": 1.0,
        "avatarSize": "md",
        "anim": True,
        "x": None,
        "y": None,
        "userPrefs": default_prefs,
    }
    if CONF_FILE.is_file():
        try:
            saved = json.loads(CONF_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass
    if not cfg.get("userPrefs") and default_prefs:
        cfg["userPrefs"] = default_prefs
    return cfg


def save_config(cfg: dict) -> None:
    try:
        CONF_DIR.mkdir(parents=True, exist_ok=True)
        CONF_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def resolve_open_target(raw: str) -> str:
    target = (raw or "").strip()
    if not target:
        return ""
    if target.startswith(("http://", "https://", "mailto:", "tel:")):
        return target
    if target.startswith("file://"):
        parsed = urllib.parse.urlparse(target)
        return urllib.parse.unquote(parsed.path)
    if target.startswith("../"):
        cand = (APP_DIR / "dist" / target).resolve()
        if cand.exists():
            return str(cand)
    p = Path(target)
    if not p.is_absolute():
        cand = (APP_DIR / p).resolve()
        if cand.exists():
            return str(cand)
        cand2 = (APP_DIR / "dist" / p).resolve()
        if cand2.exists():
            return str(cand2)
    return str(p)


def open_native_target(raw: str) -> None:
    resolved = resolve_open_target(raw)
    if not resolved:
        return
    if resolved.startswith(("http://", "https://", "mailto:", "tel:")):
        webbrowser.open(resolved)
        return
    if sys.platform.startswith("linux"):
        subprocess.Popen(["xdg-open", resolved], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", resolved], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif os.name == "nt":
        os.startfile(resolved)  # type: ignore[attr-defined]
    else:
        webbrowser.open(Path(resolved).as_uri())


def launch_browser_fallback(html_path: Path) -> int:
    url = html_path.resolve().as_uri()
    candidates = [
        "google-chrome",
        "chromium",
        "chromium-browser",
        "microsoft-edge",
        "brave-browser",
    ]
    if os.name == "nt":
        win_bins = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
        ]
        for exe in win_bins:
            if exe.is_file():
                subprocess.Popen([str(exe), f"--app={url}", "--window-size=475,700"])
                return 0
    for cmd in candidates:
        found = shutil.which(cmd)
        if found:
            subprocess.Popen(
                [found, f"--app={url}", "--window-size=475,700"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return 0
    webbrowser.open(url)
    return 0


def send_ipc_command(cmd: dict) -> bool:
    if not hasattr(socket, "AF_UNIX") or not SOCK_PATH.exists():
        return False
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        sock.settimeout(0.8)
        sock.connect(str(SOCK_PATH))
        sock.sendall(json.dumps(cmd).encode("utf-8"))
        return True
    except Exception:
        try:
            SOCK_PATH.unlink()
        except Exception:
            pass
        return False
    finally:
        sock.close()


def try_load_gtk():
    if not sys.platform.startswith("linux"):
        return None
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        from gi.repository import Gdk, Gio, GLib, Gtk
    except Exception:
        return None

    webkit = None
    for ver in ("4.1", "4.0"):
        try:
            gi.require_version("WebKit2", ver)
            from gi.repository import WebKit2 as webkit
            break
        except Exception:
            continue
    if webkit is None:
        return None

    app_indicator = None
    for mod in ("AyatanaAppIndicator3", "AppIndicator3"):
        try:
            gi.require_version(mod, "0.1")
            app_indicator = getattr(__import__("gi.repository", fromlist=[mod]), mod)
            break
        except Exception:
            continue

    return {
        "Gtk": Gtk,
        "Gdk": Gdk,
        "GLib": GLib,
        "Gio": Gio,
        "WebKit2": webkit,
        "AppIndicator": app_indicator,
    }


class VonderaDockWindow:
    def __init__(self, gtk_env: dict, start_cmd: str = "show", background: bool = False):
        self.Gtk = gtk_env["Gtk"]
        self.Gdk = gtk_env["Gdk"]
        self.GLib = gtk_env["GLib"]
        self.WebKit2 = gtk_env["WebKit2"]
        self.AppIndicator = gtk_env["AppIndicator"]

        self.cfg = load_config()
        self.win = self.Gtk.Window(type=self.Gtk.WindowType.TOPLEVEL)
        self.win.set_title("Vondera Companion")
        self.win.set_role("vondera-companion")
        if ICON_FILE.is_file():
            try:
                self.win.set_icon_from_file(str(ICON_FILE))
            except Exception:
                pass

        self.win.set_decorated(False)
        self.win.set_resizable(False)
        self.win.set_app_paintable(True)
        screen = self.win.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.win.set_visual(visual)

        self._apply_pin_state()
        self.win.set_opacity(max(0.35, min(1.0, float(self.cfg.get("opacity", 1.0)))))

        WEBKIT_DATA_DIR.mkdir(parents=True, exist_ok=True)
        manager = self.WebKit2.WebsiteDataManager(base_data_directory=str(WEBKIT_DATA_DIR))
        web_ctx = self.WebKit2.WebContext.new_with_website_data_manager(manager)

        ucm = self.WebKit2.UserContentManager()
        ucm.register_script_message_handler("vondera")
        ucm.connect("script-message-changed::vondera", self._on_js_message)

        self.webview = self.WebKit2.WebView(web_context=web_ctx, user_content_manager=ucm)
        # Keep hardware acceleration disabled so CPU stays minimal across X11/Wayland/Nvidia drivers.
        self.webview.set_background_color(self.Gdk.RGBA(0, 0, 0, 0))
        settings = self.webview.get_settings()
        settings.set_enable_javascript(True)
        settings.set_allow_file_access_from_file_urls(True)
        settings.set_allow_universal_access_from_file_urls(True)
        settings.set_enable_developer_extras(False)
        try:
            settings.set_hardware_acceleration_policy(self.WebKit2.HardwareAccelerationPolicy.NEVER)
        except Exception:
            pass

        self.webview.connect("context-menu", lambda *_a: True)
        self.webview.connect("load-changed", self._on_load_changed)
        self.win.connect("configure-event", self._on_configure)
        self.win.connect("destroy", self._on_quit)

        self.win.add(self.webview)

        self._save_timer = None
        self._land_timer = None
        self._last_pos = None
        self._last_motion_at = 0.0
        self._suppress_motion_until = 0.0
        self._pending_action = None if start_cmd in ("show", "toggle", "") else start_cmd
        self._loaded = False
        self._init_file_clipboard()

        mode = self.cfg.get("mode", "dock")
        if start_cmd == "avatar":
            mode = "avatar"
            self.cfg["mode"] = "avatar"
        elif start_cmd in ("mine", "customize"):
            mode = "dock"
            self.cfg["mode"] = "dock"
        save_config(self.cfg)

        w, h = self._mode_dims(mode)
        self.win.set_size_request(w, h)
        self.win.resize(w, h)
        self._place_window(w, h)

        self.webview.load_uri(HTML_FILE.resolve().as_uri())
        self.win.show_all()
        if background:
            self.win.hide()

        self._setup_tray()
        self._start_ipc_server()
        self._start_eye_tracker()

    def _mode_dims(self, mode: str) -> tuple[int, int]:
        if mode == "avatar":
            return AVATAR_MOUNTS.get(self.cfg.get("avatarSize", "md"), (256, 236))
        return MODES.get(mode, (460, 640))

    def _workarea(self):
        disp = self.Gdk.Display.get_default()
        mon = disp.get_primary_monitor() or disp.get_monitor(0)
        return mon.get_workarea() if mon else self.Gdk.Rectangle()

    def _place_window(self, w: int, h: int) -> None:
        area = self._workarea()
        aw = area.width or 1366
        ah = area.height or 768
        ax = area.x or 0
        ay = area.y or 0

        sx, sy = self.cfg.get("x"), self.cfg.get("y")
        if isinstance(sx, int) and isinstance(sy, int):
            x = max(ax, min(ax + aw - w, sx))
            y = max(ay, min(ay + ah - h, sy))
        else:
            x = ax + (aw - w) // 2
            y = max(ay + 24, ay + ah - h - 18)
        self.win.move(x, y)

    def _apply_pin_state(self) -> None:
        pinned = bool(self.cfg.get("pinned", True))
        self.win.set_keep_above(pinned)
        if pinned:
            self.win.stick()
        else:
            self.win.unstick()

    def _run_js(self, code: str) -> None:
        if not self._loaded:
            return
        try:
            self.webview.evaluate_javascript(code, -1, None, None, None, None, None)
        except Exception:
            try:
                self.webview.run_javascript(code, None, None, None)
            except Exception:
                pass

    def _push_native_state(self) -> None:
        state = {
            "mode": self.cfg.get("mode", "dock"),
            "pinned": bool(self.cfg.get("pinned", True)),
            "avatarSize": self.cfg.get("avatarSize", "md"),
            "anim": bool(self.cfg.get("anim", True)),
            "userPrefs": self.cfg.get("userPrefs"),
        }
        self._run_js(f"if (window.applyNativeState) window.applyNativeState({json.dumps(state, ensure_ascii=False)});")

    def _on_load_changed(self, _webview, event) -> None:
        if event != self.WebKit2.LoadEvent.FINISHED:
            return
        self._loaded = True
        self._push_native_state()
        if self._pending_action:
            act = self._pending_action
            self._pending_action = None
            self.GLib.timeout_add(160, lambda: (self._dispatch_shortcut(act), False)[1])

    def _dispatch_shortcut(self, act: str) -> None:
        if act == "mine":
            self._run_js("if (window.toggleOnlyMine) window.toggleOnlyMine(true);")
        elif act == "customize":
            self._run_js("if (window.openCustomize) window.openCustomize('add');")
        elif act == "avatar":
            self._set_mode("avatar")

    def _set_mode(self, mode: str) -> None:
        if mode not in MODES:
            mode = "dock"
        old_w, old_h = self.win.get_size()
        old_x, old_y = self.win.get_position()
        self.cfg["mode"] = mode
        w, h = self._mode_dims(mode)
        area = self._workarea()
        aw = area.width or 1366
        ah = area.height or 768
        ax = area.x or 0
        ay = area.y or 0

        cx = old_x + old_w // 2
        bottom = old_y + old_h
        nx = max(ax, min(ax + aw - w, cx - w // 2))
        ny = max(ay + 12, min(ay + ah - h - 6, bottom - h))

        self.win.set_size_request(w, h)
        self.win.resize(w, h)
        self.win.move(nx, ny)
        self.cfg["x"], self.cfg["y"] = nx, ny
        save_config(self.cfg)
        self._push_native_state()

    def _init_file_clipboard(self) -> None:
        self._clip_file_uri = ""
        self._clip_file_path = ""
        self._clip_owner = self.Gtk.Invisible()
        self._clip_owner.realize()
        atom_cb = self.Gdk.SELECTION_CLIPBOARD
        self.Gtk.selection_add_target(self._clip_owner, atom_cb, self.Gdk.Atom.intern("x-special/gnome-copied-files", False), 1)
        self.Gtk.selection_add_target(self._clip_owner, atom_cb, self.Gdk.Atom.intern("text/uri-list", False), 2)
        self.Gtk.selection_add_target(self._clip_owner, atom_cb, self.Gdk.Atom.intern("UTF8_STRING", False), 3)
        self.Gtk.selection_add_target(self._clip_owner, atom_cb, self.Gdk.Atom.intern("text/plain", False), 4)
        self._clip_owner.connect("selection-get", self._on_file_selection_get)

    def _on_file_selection_get(self, _w, sel, info, _time) -> None:
        if info == 1 and self._clip_file_uri:
            sel.set(self.Gdk.Atom.intern("x-special/gnome-copied-files", False), 8, f"copy\n{self._clip_file_uri}\n".encode("utf-8"))
        elif info == 2 and self._clip_file_uri:
            sel.set_uris([self._clip_file_uri])
        elif self._clip_file_path:
            sel.set_text(self._clip_file_path, -1)

    def _copy_file_to_clipboard(self, raw_path: str) -> None:
        resolved = resolve_open_target(raw_path)
        if not resolved or not Path(resolved).exists():
            return
        self._clip_file_path = str(Path(resolved).resolve())
        self._clip_file_uri = Path(resolved).resolve().as_uri()
        self.Gtk.selection_owner_set(self._clip_owner, self.Gdk.SELECTION_CLIPBOARD, self.Gdk.CURRENT_TIME)

    def _handle_dodge_escape(self) -> None:
        if self.cfg.get("mode") != "avatar" or not self.win.get_visible():
            return
        disp = self.Gdk.Display.get_default()
        ptr = disp.get_default_seat().get_pointer()
        _, px, py = ptr.get_position()
        ox, oy = self.win.get_position()
        w, h = self.win.get_size()
        cx, cy = ox + w / 2.0, oy + h / 2.0
        vx = cx - px
        vy = cy - py
        if abs(vx) < 8 and abs(vy) < 8:
            vx = 140 if (int(time.monotonic() * 10) % 2 == 0) else -140
            vy = -60
        mag = max(1.0, (vx * vx + vy * vy) ** 0.5)
        step = 185.0
        tx = ox + int((vx / mag) * step)
        ty = oy + int((vy / mag) * (step * 0.72))

        area = self._workarea()
        aw, ah = area.width or 1366, area.height or 768
        ax, ay = area.x or 0, area.y or 0
        min_x, max_x = ax + 8, max(ax + 8, ax + aw - w - 8)
        min_y, max_y = ay + 24, max(ay + 24, ay + ah - h - 18)

        if tx <= min_x or tx >= max_x:
            tx = max(min_x, min(max_x, ox + (200 if ox < cx + 10 and ox < (ax + aw // 2) else -200)))
        if ty <= min_y or ty >= max_y:
            ty = max(min_y, min(max_y, oy + (150 if oy < (ay + ah // 2) else -150)))

        tx = max(min_x, min(max_x, tx))
        ty = max(min_y, min(max_y, ty))
        self._suppress_motion_until = time.monotonic() + 0.45
        frames = 6
        idx = [0]

        def step_anim():
            idx[0] += 1
            t = idx[0] / float(frames)
            ease = 1.0 - (1.0 - t) ** 2
            nx = int(ox + (tx - ox) * ease)
            ny = int(oy + (ty - oy) * ease)
            self.win.move(nx, ny)
            self._last_pos = (nx, ny)
            if idx[0] >= frames:
                self.cfg["x"], self.cfg["y"] = nx, ny
                save_config(self.cfg)
                return False
            return True

        self.GLib.timeout_add(16, step_anim)

    def _start_eye_tracker(self) -> None:
        self._last_eye = (0.0, 0.0)

        def poll():
            if not self._loaded or not self.win.get_visible():
                return True
            try:
                disp = self.Gdk.Display.get_default()
                ptr = disp.get_default_seat().get_pointer()
                _, px, py = ptr.get_position()
                ox, oy = self.win.get_position()
                w, h = self.win.get_size()
                cx = ox + (w - 46 if self.cfg.get("mode") != "avatar" else w / 2.0)
                cy = oy + (115 if self.cfg.get("mode") != "avatar" else h / 2.0)
                nx = max(-1.0, min(1.0, (px - cx) / 260.0))
                ny = max(-1.0, min(1.0, (py - cy) / 220.0))
                if abs(nx - self._last_eye[0]) >= 0.08 or abs(ny - self._last_eye[1]) >= 0.08:
                    self._last_eye = (nx, ny)
                    self._run_js(f"if (window.onGlobalPointer) window.onGlobalPointer({nx:.2f}, {ny:.2f});")
            except Exception:
                pass
            return True

        self.GLib.timeout_add(95, poll)

    def _handle_roam_step(self, payload: dict) -> None:
        if self.cfg.get("mode") != "avatar" or not self.win.get_visible():
            return
        import math, random
        ox, oy = self.win.get_position()
        w, h = self.win.get_size()
        area = self._workarea()
        aw, ah = area.width or 1366, area.height or 768
        ax, ay = area.x or 0, area.y or 0
        min_x, max_x = ax + 6, max(ax + 6, ax + aw - w - 8)
        min_y, max_y = ay + 24, max(ay + 24, ay + ah - h - 18)

        action = str(payload.get("action", "free"))
        if action == "top_tab":
            tx = max(min_x, min(max_x, int(ox + payload.get("dx", random.randint(-180, 180)))))
            ty = min_y
            arc = 18
            frames = 22
        elif action == "wall_l":
            tx = min_x
            ty = max(min_y + 30, min(max_y - 30, int(oy + payload.get("dy", random.randint(-140, 140)))))
            arc = 14
            frames = 22
        elif action == "wall_r":
            tx = max_x
            ty = max(min_y + 30, min(max_y - 30, int(oy + payload.get("dy", random.randint(-140, 140)))))
            arc = 14
            frames = 22
        elif action == "superman":
            dx = int(payload.get("dx", random.choice([-1, 1]) * random.randint(240, 380)))
            dy = int(payload.get("dy", random.choice([-1, 1]) * random.randint(120, 220)))
            tx = ox + dx
            if tx < min_x or tx > max_x:
                tx = ox - dx
            tx = max(min_x, min(max_x, tx))
            ty = oy + dy
            if ty < min_y or ty > max_y:
                ty = oy - dy
            ty = max(min_y, min(max_y, ty))
            arc = 38
            frames = 18
        else:
            dx = int(payload.get("dx", 160))
            dy = int(payload.get("dy", -90))
            tx = ox + dx
            if tx < min_x or tx > max_x:
                tx = ox - dx
            tx = max(min_x, min(max_x, tx))
            ty = oy + dy
            if ty < min_y or ty > max_y:
                ty = oy - dy
            ty = max(min_y, min(max_y, ty))
            arc = int(payload.get("arc", 26))
            frames = 20

        self._suppress_motion_until = time.monotonic() + 0.95
        idx = [0]

        def step():
            idx[0] += 1
            t = idx[0] / float(frames)
            ease = t * t * (3.0 - 2.0 * t)
            nx = int(ox + (tx - ox) * ease)
            ny = int(oy + (ty - oy) * ease - arc * math.sin(t * math.pi))
            ny = max(min_y, min(max_y, ny))
            self.win.move(nx, ny)
            self._last_pos = (nx, ny)
            if idx[0] >= frames:
                self.cfg["x"], self.cfg["y"] = nx, ny
                save_config(self.cfg)
                return False
            return True

        self.GLib.timeout_add(24, step)

    def _on_configure(self, _win, event) -> bool:
        pos = (int(event.x), int(event.y))
        now = time.monotonic()
        if self._last_pos is not None and pos != self._last_pos and now >= self._suppress_motion_until:
            dx = pos[0] - self._last_pos[0]
            dy = pos[1] - self._last_pos[1]
            if (now - self._last_motion_at) >= 0.11 and self._loaded:
                self._last_motion_at = now
                self._run_js(f"if (window.onNativeDragMotion) window.onNativeDragMotion({dx}, {dy}, false);")
            if self._land_timer:
                self.GLib.source_remove(self._land_timer)
            self._land_timer = self.GLib.timeout_add(190, self._notify_landed)
        self._last_pos = pos

        if self._save_timer:
            self.GLib.source_remove(self._save_timer)
        self._save_timer = self.GLib.timeout_add(350, self._flush_pos)
        return False

    def _notify_landed(self) -> bool:
        self._land_timer = None
        if self._loaded:
            self._run_js("if (window.onNativeDragMotion) window.onNativeDragMotion(0, 0, true);")
        return False

    def _flush_pos(self) -> bool:
        self._save_timer = None
        x, y = self.win.get_position()
        self.cfg["x"], self.cfg["y"] = x, y
        save_config(self.cfg)
        return False

    def _on_js_message(self, _ucm, result) -> None:
        try:
            raw = result.get_js_value().to_string()
            msg = json.loads(raw)
        except Exception:
            return
        action = msg.get("action")
        payload = msg.get("payload") or {}

        if action == "drag":
            disp = self.Gdk.Display.get_default()
            ptr = disp.get_default_seat().get_pointer()
            _, rx, ry = ptr.get_position()
            self.win.begin_move_drag(1, int(rx), int(ry), self.Gdk.CURRENT_TIME)
        elif action == "context_menu":
            self._show_context_menu()
        elif action == "copy":
            txt = str(payload.get("text", ""))
            cb = self.Gtk.Clipboard.get(self.Gdk.SELECTION_CLIPBOARD)
            cb.set_text(txt, -1)
            cb.store()
        elif action == "copy_file":
            self._copy_file_to_clipboard(str(payload.get("path", "")))
        elif action == "dodge_escape":
            self._handle_dodge_escape()
        elif action == "roam_step":
            self._handle_roam_step(payload)
        elif action == "open_path":
            open_native_target(str(payload.get("path", "")))
        elif action == "save_file":
            self._dialog_save_file(str(payload.get("filename", "vondera_export.txt")), str(payload.get("content", "")))
        elif action == "pick_path":
            self._dialog_pick_path(str(payload.get("kind", "file")))
        elif action == "set_mode":
            self._set_mode(str(payload.get("mode", "dock")))
        elif action == "set_pin":
            self.cfg["pinned"] = bool(payload.get("pinned", not self.cfg.get("pinned", True)))
            self._apply_pin_state()
            save_config(self.cfg)
            self._push_native_state()
        elif action == "set_opacity":
            op = max(0.35, min(1.0, float(payload.get("opacity", 1.0))))
            self.cfg["opacity"] = op
            self.win.set_opacity(op)
            save_config(self.cfg)
        elif action == "set_avatar_size":
            sz = str(payload.get("size", "md"))
            if sz in AVATAR_MOUNTS:
                self.cfg["avatarSize"] = sz
                save_config(self.cfg)
                if self.cfg.get("mode") == "avatar":
                    self._set_mode("avatar")
                else:
                    self._push_native_state()
        elif action == "save_prefs":
            if isinstance(payload, dict):
                self.cfg["userPrefs"] = payload.get("prefs") if "prefs" in payload else payload
                save_config(self.cfg)
        elif action == "hide":
            self.win.hide()

    def _dialog_save_file(self, filename: str, content: str) -> None:
        dlg = self.Gtk.FileChooserDialog(
            title="حفظ ملف",
            parent=self.win,
            action=self.Gtk.FileChooserAction.SAVE,
        )
        dlg.add_buttons(
            self.Gtk.STOCK_CANCEL, self.Gtk.ResponseType.CANCEL,
            self.Gtk.STOCK_SAVE, self.Gtk.ResponseType.OK,
        )
        dlg.set_do_overwrite_confirmation(True)
        dlg.set_current_name(filename)
        if dlg.run() == self.Gtk.ResponseType.OK:
            out_path = Path(dlg.get_filename())
            out_path.write_text(content, encoding="utf-8")
        dlg.destroy()

    def _dialog_pick_path(self, kind: str) -> None:
        is_dir = kind == "folder"
        dlg = self.Gtk.FileChooserDialog(
            title="اختر مجلد" if is_dir else "اختر ملف",
            parent=self.win,
            action=self.Gtk.FileChooserAction.SELECT_FOLDER if is_dir else self.Gtk.FileChooserAction.OPEN,
        )
        dlg.add_buttons(
            self.Gtk.STOCK_CANCEL, self.Gtk.ResponseType.CANCEL,
            self.Gtk.STOCK_OPEN, self.Gtk.ResponseType.OK,
        )
        if dlg.run() == self.Gtk.ResponseType.OK:
            picked = Path(dlg.get_filename())
            try:
                rel = picked.resolve().relative_to(APP_DIR).as_posix()
                path_val = rel
            except Exception:
                path_val = str(picked)
            info = {"path": path_val, "name": picked.name, "kind": kind}
            self._run_js(f"if (window.onNativePathPicked) window.onNativePathPicked({json.dumps(info, ensure_ascii=False)});")
        dlg.destroy()

    def _toggle_visible(self) -> None:
        if self.win.get_visible():
            self.win.hide()
        else:
            self.win.show_all()
            self.win.present()

    def _show_window(self) -> None:
        self.win.show_all()
        self.win.present()

    def _build_menu(self) -> object:
        menu = self.Gtk.Menu()

        def add_item(label: str, cb):
            it = self.Gtk.MenuItem(label=label)
            it.connect("activate", lambda *_: cb())
            menu.append(it)

        add_item("إظهار / إخفاء", self._toggle_visible)
        add_item("وضع الدوك (Dock)", lambda: (self._show_window(), self._set_mode("dock")))
        add_item("وضع الأفاتر (Vondi)", lambda: (self._show_window(), self._set_mode("avatar")))
        add_item("الوضع العريض (Wide)", lambda: (self._show_window(), self._set_mode("wide")))
        menu.append(self.Gtk.SeparatorMenuItem())
        add_item("اختياراتي فقط (Only Mine)", lambda: (self._show_window(), self._dispatch_shortcut("mine")))
        add_item("تخصيص الشاشة (+ / -)", lambda: (self._show_window(), self._dispatch_shortcut("customize")))

        dance_menu = self.Gtk.Menu()
        for code, lbl in [
            ("sing", "غُنا وموال 🎤"),
            ("groove", "ديسكو 🪩"),
            ("breakdance", "بريك دانس ⚡"),
            ("backflip", "شقلبة 🤸"),
            ("moonwalk", "مون ووك 🕺"),
            ("dab", "داب 🔥"),
            ("shades", "نظارة روقان 😎"),
            ("karate", "كاراتيه 🥋"),
            ("hover", "طيران 🛸"),
            ("spin", "لفة 360° 🌀"),
            ("flex", "عضلات 💪"),
            ("wave", "تحية ✋"),
        ]:
            di = self.Gtk.MenuItem(label=lbl)
            di.connect("activate", lambda _w, c=code: self._run_js(f"if (window.triggerDance) window.triggerDance({json.dumps(c)});"))
            dance_menu.append(di)
        dance_root = self.Gtk.MenuItem(label="حركات فوندي (Dance)")
        dance_root.set_submenu(dance_menu)
        menu.append(dance_root)

        menu.append(self.Gtk.SeparatorMenuItem())
        add_item("إلغاء/تفعيل التثبيت أعلى النوافذ", lambda: self._on_toggle_pin())
        add_item("إعادة تحميل", lambda: self.webview.reload())
        add_item("إغلاق نهائي", self._on_quit)
        menu.show_all()
        return menu

    def _on_toggle_pin(self) -> None:
        self.cfg["pinned"] = not bool(self.cfg.get("pinned", True))
        self._apply_pin_state()
        save_config(self.cfg)
        self._push_native_state()

    def _show_context_menu(self) -> None:
        menu = self._build_menu()
        menu.popup_at_pointer(None)

    def _setup_tray(self) -> None:
        if not self.AppIndicator:
            self._indicator = None
            return
        icon_val = str(ICON_FILE) if ICON_FILE.is_file() else "applications-internet"
        ind = self.AppIndicator.Indicator.new(
            "vondera-companion-widget",
            icon_val,
            self.AppIndicator.IndicatorCategory.APPLICATION_STATUS,
        )
        ind.set_status(self.AppIndicator.IndicatorStatus.ACTIVE)
        ind.set_title("Vondera Companion")
        ind.set_menu(self._build_menu())
        self._indicator = ind

    def _start_ipc_server(self) -> None:
        if not hasattr(socket, "AF_UNIX"):
            return
        try:
            if SOCK_PATH.exists():
                SOCK_PATH.unlink()
        except Exception:
            pass
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(str(SOCK_PATH))
        srv.listen(5)

        def loop():
            while True:
                try:
                    conn, _ = srv.accept()
                except OSError:
                    break
                try:
                    raw = conn.recv(4096).decode("utf-8", errors="ignore")
                    conn.close()
                    if raw:
                        msg = json.loads(raw)
                        self.GLib.idle_add(self._handle_ipc, msg)
                except Exception:
                    pass

        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def _handle_ipc(self, msg: dict) -> bool:
        cmd = msg.get("cmd", "toggle")
        if cmd == "toggle":
            self._toggle_visible()
        elif cmd == "show":
            self._show_window()
        elif cmd in ("mine", "customize", "avatar"):
            self._show_window()
            if cmd == "avatar":
                self._set_mode("avatar")
            else:
                self._dispatch_shortcut(cmd)
        elif cmd == "dock":
            self._show_window()
            self._set_mode("dock")
        return False

    def _on_quit(self, *_args) -> None:
        try:
            if SOCK_PATH.exists():
                SOCK_PATH.unlink()
        except Exception:
            pass
        self.Gtk.main_quit()


def parse_args():
    p = argparse.ArgumentParser(description="Vondera Companion Dock & Sales Widget")
    p.add_argument("--dock-toggle", action="store_true", help="Toggle Dock widget visibility or launch")
    p.add_argument("--dock-mine", action="store_true", help="Show 'Only My Items' view")
    p.add_argument("--dock-customize", action="store_true", help="Open quick customization drawer")
    p.add_argument("--avatar-mode", action="store_true", help="Switch to floating Avatar mode")
    p.add_argument("--background", action="store_true", help="Start ready in background without popping up immediately")
    p.add_argument("--show", action="store_true", help="Force show window")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    html_path = ensure_built_html()

    cmd = "show"
    if args.dock_mine:
        cmd = "mine"
    elif args.dock_customize:
        cmd = "customize"
    elif args.avatar_mode:
        cmd = "avatar"
    elif args.dock_toggle:
        cmd = "toggle"

    # Signal existing running desktop widget if already active
    if not args.background and send_ipc_command({"cmd": cmd}):
        return 0

    gtk_env = try_load_gtk()
    if gtk_env is None:
        if sys.platform.startswith("linux"):
            print(
                "Note: GTK3/WebKit2GTK not found — opening Chrome/Browser App Mode.\n"
                "For native transparent Dock/Avatar mode on Ubuntu/Debian run:\n"
                "  sudo apt install -y python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1",
                file=sys.stderr,
            )
        return launch_browser_fallback(html_path)

    VonderaDockWindow(gtk_env, start_cmd=cmd, background=bool(args.background))
    gtk_env["Gtk"].main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
