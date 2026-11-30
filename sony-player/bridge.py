#!/usr/bin/env python3
"""Now-playing bridge for the DSX-A410BT web app.

Reads whatever media is playing in the OS and serves it on http://127.0.0.1:8765
  GET  /now            -> {"title","artist","album","playing"}
  POST /cmd/<playpause|next|prev>

Linux:   needs `playerctl`           (sudo apt install playerctl)
macOS:   Spotify / Music apps        (no extra install)
Windows: pip install winsdk          (any app that shows in the media overlay)
Use --demo to serve fake tracks for trying the UI.
"""
import json, subprocess, sys, platform, time, asyncio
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
def now_mac():
    for app in MAC_APPS:
        if run(["osascript", "-e", f'application "{app}" is running']) != "true": continue
        out = run(["osascript", "-e", f'tell application "{app}" to (player state as string) & "\t" & (name of current track) & "\t" & (artist of current track) & "\t" & (album of current track)'])
        p = (out.split("\t") + ["", "", "", ""])[:4]
        if p[1]: return dict(playing=p[0] == "playing", title=p[1], artist=p[2], album=p[3])
    return dict(playing=False, title="", artist="", album="")

def cmd_mac(c):
    verb = {"playpause": "playpause", "next": "next track", "prev": "previous track"}[c]
    for app in MAC_APPS:
        if run(["osascript", "-e", f'application "{app}" is running']) == "true":
            run(["osascript", "-e", f'tell application "{app}" to {verb}']); return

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
        if self.path.startswith("/now"):
            try: d = demo_now() if DEMO else NOW()
            except Exception: d = dict(playing=False, title="", artist="", album="")
            self._send(200, json.dumps(d).encode())
        else: self._send(404)
    def do_POST(self):
        c = self.path.rsplit("/", 1)[-1]
        if c in ("playpause", "next", "prev") and CMD and not DEMO:
            try: CMD(c)
            except Exception: pass
            self._send(200)
        else: self._send(200 if DEMO else 404)
    def log_message(self, *a): pass

if __name__ == "__main__":
    if not NOW and not DEMO: sys.exit(f"Unsupported OS: {OS}")
    print(f"Now-playing bridge on http://127.0.0.1:{PORT}  ({'demo' if DEMO else OS})  Ctrl+C to stop")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
