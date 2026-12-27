"""Live K2 on frames sent by a phone (Ray-Ban Meta -> phone app -> this Mac), with spoken lines sent back.

The phone posts JPEG frames; K2 looks at them as in E207 (two 320 px frames 1 s apart + the motion-verb definitions),
whenever the observer is free, or with E215's skip rule (`--skip`). Every FOOD line feeds the agent's policy
(scripts/agent/policy.py); the lines it decides to speak wait at /say for the phone's voice. Not wired yet: the
missed-step alerts, which need a step tracker that works in the author's kitchen (the current heads are trained on
CaptainCook4D's two recipes). So the only spoken line today is the pan check (AG09), plus `/test` for the sound path.

HTTP, standard library only; nothing leaves the local network. Every request needs the session's token (printed at
start, header X-Token or ?token=). Traffic is plain HTTP: use a private network.
  POST /frame   body = one JPEG; optional header X-T = capture time in seconds (only differences are used)
  GET  /say     the lines to speak now, [{t, severity, earcon, text}]; each is returned once
  GET  /test    queues one test line
  GET  /status  frames, looks, delays, the last look
  GET  /        a page with the last looks, for the Mac's own screen
`serve [--host H] [--port P] [--skip] [--record] [--seconds S]`: a session in data/live/<start time>/ (looks.jsonl,
said.jsonl; frames only with --record). data/live is git-ignored: the author's footage is never committed.
`replay VIDEO URL TOKEN [SECONDS]`: plays a local video file as the phone would (4 fps), to test without glasses.
"""
import argparse
import hmac
import json
import secrets
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import cv2
import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/agent"]

FPS, SIDE, MAX_BODY, STALE = 4.0, 320, 4_000_000, 3.0
PAGE = """<!doctype html><meta charset="utf-8"><title>K2 live</title><style>body{font:18px system-ui;margin:2rem}
td{padding:.2rem 1rem .2rem 0}</style><h1>K2 live</h1><p id="s"></p><table id="r"></table><script>
const k=new URLSearchParams(location.search).get("token");
setInterval(async()=>{const d=await(await fetch("/status?token="+k)).json();
s.textContent=`${d.frames} frames, ${d.looks} looks, ${d.look_s} s a look, answer ${d.answer_age_s} s after its frame`
+(d.receiving?"":" (no frames arriving)");
r.replaceChildren(...d.last.map(x=>{const t=document.createElement("tr");
for(const v of [x.t.toFixed(0)+" s",x.food,x.action,x.thing]){const c=document.createElement("td");c.textContent=v??"";
t.append(c)}return t}))},1000)</script>"""


class Session:
    """The newest second of frames, the looks made and the lines waiting to be spoken (shared by the threads)."""

    def __init__(self, out, record=False):
        self.out, self.record, self.lock = out, record, threading.Lock()
        self.ring, self.rows, self.say, self.n = [], [], [], 0
        self.t0 = self.first = None
        out.mkdir(parents=True, exist_ok=True)
        if record:
            (out / "frames").mkdir(exist_ok=True)

    def frame(self, jpeg, stamp=None):
        """One frame in; False if it is not an image or is older than the newest one."""
        img = cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            return False
        f = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        with self.lock:
            now = time.perf_counter()
            if self.t0 is None:
                self.t0, self.first = now, stamp
            t = now - self.t0 if stamp is None or self.first is None else stamp - self.first
            if self.ring and t <= self.ring[-1][0]:
                return False
            self.ring.append((t, now, f))
            while len(self.ring) > 2 and self.ring[1][0] <= t - 1.0:  # keep the frame about 1 s before the newest
                self.ring.pop(0)
            self.n += 1
            k = self.n
        if self.record:
            (self.out / "frames" / f"{k:06d}_{t:.2f}.jpg").write_bytes(jpeg)
        return True

    def pair(self):
        """(t, arrival, frame ~1 s before, newest frame), or None while no fresh frame is there."""
        with self.lock:
            if not self.ring or time.perf_counter() - self.ring[-1][1] > STALE:
                return None
            t, at, f = self.ring[-1]
            return t, at, self.ring[0][2] if t - self.ring[0][0] < 2.5 else f, f

    def speak(self, lines):
        with self.lock:
            self.say += lines
        with open(self.out / "said.jsonl", "a") as h:
            h.writelines(json.dumps(u) + "\n" for u in lines)

    def take(self):
        with self.lock:
            now, self.say = self.say, []
        return now

    def look(self, row):
        with self.lock:
            self.rows.append(row)
        with open(self.out / "looks.jsonl", "a") as h:
            h.write(json.dumps(row) + "\n")

    def status(self):
        with self.lock:
            R = self.rows
            med = lambda k: round(float(np.median([r[k] for r in R])), 2) if R else None  # noqa: E731
            return {"frames": self.n, "looks": len(R), "look_s": med("look_s"), "answer_age_s": med("age_s"),
                    "receiving": bool(self.ring) and time.perf_counter() - self.ring[-1][1] < STALE,
                    "last": [{"t": r["t"], **{k: r["text"].get(k) for k in ("food", "action", "thing")}} for r in R[:-9:-1]]}


def handler(ses, token):
    class H(BaseHTTPRequestHandler):
        timeout = 10

        def log_message(self, *a):
            pass

        def reply(self, code, body=b"", kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def allowed(self):
            got = self.headers.get("X-Token") or parse_qs(urlparse(self.path).query).get("token", [""])[0]
            return hmac.compare_digest(got.encode(), token.encode())

        def do_POST(self):
            try:
                n, x = int(self.headers.get("Content-Length", 0)), self.headers.get("X-T")
                stamp = float(x) if x else None
            except ValueError:
                return self.reply(400)
            if not self.allowed() or urlparse(self.path).path != "/frame" or not 0 < n <= MAX_BODY:
                self.close_connection = True
                return self.reply(403 if not self.allowed() else 400)
            self.reply(200 if ses.frame(self.rfile.read(n), stamp) else 422)

        def do_GET(self):
            path = urlparse(self.path).path
            if not self.allowed():
                return self.reply(403)
            if path == "/":
                return self.reply(200, PAGE.encode(), "text/html; charset=utf-8")
            if path == "/test":
                ses.speak([{"t": None, "severity": 1, "earcon": None, "text": "Test: can you hear me?"}])
            get = {"/say": ses.take, "/status": ses.status, "/test": lambda: "queued"}.get(path)
            self.reply(200, json.dumps(get()).encode()) if get else self.reply(404)
    return H


def observe(ses, skip, stop):
    """K2's looks on the newest frames until `stop`."""
    from e203_two_frames import TwoFrames
    from e204_verb_defs import DEFS
    from e215_live_skip import Skip, thumb
    from k2_bench.models import load_model
    from policy import Policy
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = DEFS
    obs._ask = ask = TwoFrames(obs)
    ask.before = np.zeros((SIDE, SIDE, 3), np.uint8)
    obs.reset()
    obs.observe(ask.before)  # warm-up and prefix snapshot
    obs.reset()
    print("K2 is ready", flush=True)
    pol, rule, last = Policy(), Skip() if skip else None, None
    while not stop.is_set():
        p = ses.pair()
        if p is None or p[0] == last or (rule and last is not None and p[0] - last < 2.0):
            time.sleep(0.02)
            continue
        t, at, ask.before, f = p
        last = t
        if rule and not rule(t, thumb(f)):
            continue
        obs.t_now, s = t, time.perf_counter()
        text = getattr(obs.observe(f), "text", None) or {}
        end = time.perf_counter()
        ses.look({"t": round(t, 2), "look_s": round(end - s, 3), "age_s": round(end - at, 3), "text": text})
        pol.food(t, text.get("food"))
        lines = pol.tick(t)
        if lines:
            ses.speak(lines)


def serve(a):
    token, stop = secrets.token_urlsafe(9), threading.Event()
    ses = Session(Path("data/live") / time.strftime("%Y%m%d-%H%M%S"), a.record)
    web = ThreadingHTTPServer((a.host, a.port), handler(ses, token))
    threading.Thread(target=web.serve_forever, daemon=True).start()
    print(f"session {ses.out}\nhttp://{a.host}:{web.server_port}/?token={token}", flush=True)
    if a.seconds:
        threading.Timer(a.seconds, stop.set).start()
    try:
        observe(ses, a.skip, stop)
    except KeyboardInterrupt:
        pass
    web.shutdown()
    print(json.dumps({k: v for k, v in ses.status().items() if k != "last"}))


def replay(video, url, token, seconds=None):
    from k2_bench.video import sample_frames
    t0, late = time.perf_counter(), 0
    for t, f in sample_frames(video, FPS, max_seconds=seconds):
        wait = t0 + t - time.perf_counter()
        time.sleep(max(0, wait))
        late += wait < -0.25
        ok, j = cv2.imencode(".jpg", cv2.cvtColor(f, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        q = urllib.request.Request(url.rstrip("/") + "/frame", j.tobytes(), {"X-Token": token, "X-T": f"{t:.3f}"})
        urllib.request.urlopen(q, timeout=10).read()
    print("sent, frames more than 0.25 s late:", late)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1", help="this Mac only by default; its Wi-Fi address to reach the phone")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--skip", action="store_true")
    s.add_argument("--record", action="store_true")
    s.add_argument("--seconds", type=float)
    r = sub.add_parser("replay")
    r.add_argument("video")
    r.add_argument("url")
    r.add_argument("token")
    r.add_argument("seconds", type=float, nargs="?")
    a = ap.parse_args()
    serve(a) if a.cmd == "serve" else replay(a.video, a.url, a.token, a.seconds)
