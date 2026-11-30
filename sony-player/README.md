# DSX-A410BT "Now Playing" head unit

A Sony DSX-A410BT-style faceplate that shows whatever is playing on your computer.

## Run
```bash
cd sony-player
python3 bridge.py          # now-playing bridge (add --demo to try fake tracks)
python3 -m http.server 8000   # then open http://localhost:8000
```
(`index.html` also works opened directly from disk.)

- **Track info**: `bridge.py` reads the OS media session (Linux `playerctl`, macOS Spotify/Music, Windows `pip install winsdk`).
- **Spectrum**: press SRC → SYSTEM (or preset 5) and share a tab / system audio when the browser asks.
- **USB**: click the USB port to play your own files with EQ + EXTRA BASS.
