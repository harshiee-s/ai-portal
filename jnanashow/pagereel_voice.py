"""
PageReel Voice helper
---------------------
Gives PageReel free, natural Microsoft voices (Indian English Neerja / Prabhat,
Hindi, Kannada, Tamil, Telugu, Malayalam, Marathi, Bengali, Gujarati and more)
using the free edge-tts library. No account or API key needed.

Start it by double-clicking "Start PageReel (Windows).bat" or
"Start PageReel (Mac).command". It opens PageReel in your browser.
Keep this window open while you make videos. Close it when you're done.
"""
import asyncio
import io
import json
import math
import os
import struct
import subprocess
import sys
import threading
import time
import wave
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = 5577
HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = os.environ.get("PAGEREEL_FAKE") == "1"   # testing only: a tone instead of a real voice


def ensure_edge_tts():
    try:
        import edge_tts  # noqa: F401
        return
    except ImportError:
        pass
    print("Installing the free voice engine (edge-tts). This happens only once…")
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "edge-tts"]
    if subprocess.call(cmd) != 0:
        subprocess.call(cmd + ["--user"])
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        print("\nCouldn't install edge-tts. Check your internet connection and run this again.")
        input("Press Enter to close.")
        sys.exit(1)


if not FAKE:
    ensure_edge_tts()
    import edge_tts

_voice_cache = {"at": 0, "list": []}
_lock = threading.Lock()

# Voices we put first because they suit Indian students best
PREFERRED = ["en-IN-NeerjaExpressiveNeural", "en-IN-NeerjaNeural", "en-IN-PrabhatNeural"]


def all_voices():
    with _lock:
        if _voice_cache["list"] and time.time() - _voice_cache["at"] < 6 * 3600:
            return _voice_cache["list"]
    if FAKE:
        vs = [{"ShortName": "en-IN-NeerjaNeural", "Gender": "Female", "Locale": "en-IN"},
              {"ShortName": "en-IN-PrabhatNeural", "Gender": "Male", "Locale": "en-IN"},
              {"ShortName": "hi-IN-SwaraNeural", "Gender": "Female", "Locale": "hi-IN"}]
    else:
        vs = asyncio.run(edge_tts.list_voices())
    out = [{"name": v["ShortName"], "gender": v.get("Gender", ""), "locale": v.get("Locale", "")} for v in vs]
    with _lock:
        _voice_cache.update(at=time.time(), list=out)
    return out


def voices_for(lang):
    lang = (lang or "en-IN").lower()
    vs = [v for v in all_voices() if v["locale"].lower() == lang]
    vs.sort(key=lambda v: (PREFERRED.index(v["name"]) if v["name"] in PREFERRED else 99, v["name"]))
    return vs


def fake_audio(text):
    sr, sec = 24000, max(1.5, len(text) / 15)
    buf = io.BytesIO()
    w = wave.open(buf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(2 * math.pi * 330 * i / sr))) for i in range(int(sec * sr))))
    w.close()
    return buf.getvalue(), "audio/wav"


async def _speak(text, voice, rate):
    com = edge_tts.Communicate(text, voice, rate=rate)
    data = bytearray()
    async for chunk in com.stream():
        if chunk.get("type") == "audio":
            data.extend(chunk["data"])
    return bytes(data)


def speak(text, voice, rate):
    if FAKE:
        return fake_audio(text)
    last = None
    for attempt in range(3):             # the free service sometimes drops a request; retry
        try:
            data = asyncio.run(_speak(text, voice, rate))
            if data:
                return data, "audio/mpeg"
        except Exception as e:           # noqa: BLE001
            last = e
        time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"The voice service didn't answer ({last}). Check your internet connection.")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):   # keep the window quiet
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html", "/PageReel.html"):
            p = os.path.join(HERE, "PageReel.html")
            if os.path.exists(p):
                return self._send(200, open(p, "rb").read(), "text/html; charset=utf-8")
            return self._send(404, {"error": "PageReel.html is missing from this folder."})
        if u.path == "/health":
            return self._send(200, {"ok": True, "app": "pagereel-voice", "version": 1})
        if u.path == "/voices":
            lang = parse_qs(u.query).get("lang", ["en-IN"])[0]
            try:
                return self._send(200, {"voices": voices_for(lang)})
            except Exception as e:       # noqa: BLE001
                return self._send(502, {"error": f"Couldn't load voices ({e}). Check your internet connection."})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/speak":
            return self._send(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            req = json.loads(self.rfile.read(n) or b"{}")
            text = str(req.get("text", "")).strip()[:4000]
            voice = str(req.get("voice", "en-IN-NeerjaNeural"))
            rate = str(req.get("rate", "-5%"))
            if not text:
                return self._send(400, {"error": "No text to speak."})
            audio, ctype = speak(text, voice, rate)
            self._send(200, audio, ctype)
        except Exception as e:           # noqa: BLE001
            self._send(502, {"error": str(e)})


def main():
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"PageReel Voice is already running. Opening PageReel…")
        webbrowser.open(f"http://127.0.0.1:{PORT}/")
        time.sleep(2)
        return
    url = f"http://127.0.0.1:{PORT}/"
    print("=" * 56)
    print("  PageReel Voice is running.")
    print(f"  PageReel: {url}")
    print("  Keep this window open while you make videos.")
    print("  Close it (or press Ctrl+C) when you're done.")
    print("=" * 56)
    if os.environ.get("PAGEREEL_NO_BROWSER") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
