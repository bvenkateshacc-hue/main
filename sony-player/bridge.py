#!/usr/bin/env python3
"""Now-playing bridge for the DSX-A410BT web app.

Reads whatever media is playing in the OS and serves it on http://127.0.0.1:8765
  GET  /now            -> {"title","artist","album","playing"}
  POST /cmd/<playpause|next|prev>

Linux:   needs `playerctl`           (sudo apt install playerctl)
macOS:   Spotify / Music apps, or Spotify Web in Chrome/Brave/Edge/Arc/Safari
         (web play/pause/next needs: Chrome > View > Developer > Allow JavaScript from Apple Events;
          Safari > Develop > Allow JavaScript from Apple Events)
Windows: pip install winsdk          (any app that shows in the media overlay)
Use --demo to serve fake tracks for trying the UI.
"""
import json, os, re, subprocess, sys, platform, time, asyncio
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765
OS = platform.system()
DEMO = '--demo' in sys.argv
DEMO_TRACKS = [("Midnight City", "M83", "Hurry Up, We're Dreaming"), ("Blinding Lights", "The Weeknd", "After Hours"),
               ("Instant Crush", "Daft Punk", "Random Access Memories")]

def run(cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=3).stdout.strip()
    except Exception: return ""

def now_linux():
    out = run(["playerctl", "metadata", "--format", "{{status}}\t{{title}}\t{{artist}}\t{{album}}"])
    p = (out.split("\t") + ["", "", "", ""])[:4]
    return dict(playing=p[0] == "Playing", title=p[1], artist=p[2], album=p[3])

def cmd_linux(c): run(["playerctl", {"playpause": "play-pause", "next": "next", "prev": "previous"}[c]])

MAC_APPS = ["Spotify", "Music"]
# Spotify Web Player running in a browser tab (title is "Song \u2022 Artist")
CHROMIUM = ["Google Chrome", "Brave Browser", "Microsoft Edge", "Arc", "Vivaldi"]
WEB_JS = {"playpause": "control-button-playpause", "next": "control-button-skip-forward", "prev": "control-button-skip-back"}

def mac_running(app): return run(["osascript", "-e", f'application "{app}" is running']) == "true"

def mac_web_title():
    for app in CHROMIUM + ["Safari"]:
        if not mac_running(app): continue
        name = "name" if app == "Safari" else "title"
        out = run(["osascript", "-e", f'''tell application "{app}"
repeat with w in windows
repeat with t in tabs of w
if (URL of t) contains "open.spotify.com" then return {name} of t
end repeat
end repeat
end tell'''])
        if out: return out
    return ""

def mac_web_click(c):
    js = f"document.querySelector('[data-testid=\"{WEB_JS[c]}\"]').click()"
    for app in CHROMIUM + ["Safari"]:
        if not mac_running(app): continue
        call = f'do JavaScript "{js.replace(chr(34), chr(92)+chr(34))}" in t' if app == "Safari" else f'execute t javascript "{js.replace(chr(34), chr(92)+chr(34))}"'
        cond = 'URL of t contains "open.spotify.com"'
        run(["osascript", "-e", f'''tell application "{app}"
repeat with w in windows
repeat with t in tabs of w
if ({cond}) then {call}
end repeat
end repeat
end tell'''])

def now_mac():
    for app in MAC_APPS:
        if not mac_running(app): continue
        out = run(["osascript", "-e", f'tell application "{app}" to (player state as string) & "\t" & (name of current track) & "\t" & (artist of current track) & "\t" & (album of current track)'])
        p = (out.split("\t") + ["", "", "", ""])[:4]
        if p[1]: return dict(playing=p[0] == "playing", title=p[1], artist=p[2], album=p[3])
    t = mac_web_title()
    if "\u2022" in t:                       # a track is loaded in the web player
        title, artist = [x.strip() for x in t.split("\u2022", 1)]
        return dict(playing=True, title=title, artist=artist, album="")
    return dict(playing=False, title="", artist="", album="")

def cmd_mac(c):
    verb = {"playpause": "playpause", "next": "next track", "prev": "previous track"}[c]
    for app in MAC_APPS:
        if mac_running(app):
            run(["osascript", "-e", f'tell application "{app}" to {verb}']); return
    mac_web_click(c)

async def _win(c=None):
    from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as M
    s = (await M.request_async()).get_current_session()
    if not s: return dict(playing=False, title="", artist="", album="")
    if c == "playpause": await s.try_toggle_play_pause_async(); return
    if c == "next": await s.try_skip_next_async(); return
    if c == "prev": await s.try_skip_previous_async(); return
    i = await s.try_get_media_properties_async()
    return dict(playing=s.get_playback_info().playback_status == 4, title=i.title, artist=i.artist, album=i.album_title)

def now_win(): return asyncio.run(_win())
def cmd_win(c): asyncio.run(_win(c))

NOW, CMD = {"Linux": (now_linux, cmd_linux), "Darwin": (now_mac, cmd_mac), "Windows": (now_win, cmd_win)}.get(OS, (None, None))

DEMO_VOL = [40]
def get_volume():
    if DEMO: return DEMO_VOL[0]
    try:
        if OS == "Darwin": return int(run(["osascript", "-e", "output volume of (get volume settings)"]))
        if OS == "Linux":
            m = re.search(r"(\d+)%", run(["pactl", "get-sink-volume", "@DEFAULT_SINK@"])); return int(m.group(1)) if m else None
    except Exception: pass
    return None

def set_volume(n):
    n = max(0, min(100, int(n)))
    if DEMO: DEMO_VOL[0] = n; return
    if OS == "Darwin": run(["osascript", "-e", f"set volume output volume {n}"])
    elif OS == "Linux": run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{n}%"])

def set_mute(m):
    if DEMO: return
    if OS == "Darwin": run(["osascript", "-e", f"set volume output muted {'true' if m else 'false'}"])
    elif OS == "Linux": run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1" if m else "0"])

def demo_now():
    i = int(time.time() // 25) % len(DEMO_TRACKS); t = DEMO_TRACKS[i]
    return dict(playing=True, title=t[0], artist=t[1], album=t[2])

class H(BaseHTTPRequestHandler):
    def _send(self, code, body=b"{}"):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.send_header("Content-Type", "application/json")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._send(204, b"")
    def do_GET(self):
        if self.path in ("/", "/index.html"):          # serve the app itself, so the page and bridge share an origin
            try: body = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "rb").read()
            except OSError: return self._send(404)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)
        elif self.path.startswith("/now"):
            try: d = demo_now() if DEMO else NOW()
            except Exception: d = dict(playing=False, title="", artist="", album="")
            v = get_volume()
            if v is not None: d['volume'] = v
            self._send(200, json.dumps(d).encode())
        else: self._send(404)
    def do_POST(self):
        parts = self.path.strip("/").split("/")
        try:
            if parts[0] == "cmd" and parts[1] in ("playpause", "next", "prev") and CMD and not DEMO: CMD(parts[1])
            elif parts[0] == "vol": set_volume(parts[1])
            elif parts[0] == "mute": set_mute(parts[1] == "1")
            else: return self._send(404)
        except Exception: pass
        self._send(200)
    def log_message(self, *a): pass

if __name__ == "__main__":
    if not NOW and not DEMO: sys.exit(f"Unsupported OS: {OS}")
    print(f"Open the app at http://localhost:{PORT}\nNow-playing bridge on http://127.0.0.1:{PORT}  ({'demo' if DEMO else OS})  Ctrl+C to stop")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
