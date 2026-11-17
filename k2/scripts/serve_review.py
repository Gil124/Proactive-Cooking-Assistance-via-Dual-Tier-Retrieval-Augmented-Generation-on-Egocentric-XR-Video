"""Serve k2/ on localhost so the review pages can play video (Safari needs HTTP with byte
ranges; it will not play a video from a file:// page). Local only, 127.0.0.1.
Usage: uv run python scripts/serve_review.py [--port 8765]
then open http://127.0.0.1:8765/results/runs/dev06b/understanding/index.html
"""
import argparse
import os
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class RangeHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # Safari streams video more reliably with keep-alive

    def send_head(self):
        self._left = None  # one handler serves every request of a kept-alive connection
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        path = self.translate_path(self.path)
        if not m or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        start = int(m[1]) if m[1] else max(0, size - int(m[2] or 0))
        end = min(int(m[2]), size - 1) if m[1] and m[2] else size - 1
        if start >= size:
            self.send_error(416)
            return None
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self._left = end - start + 1
        return f

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def copyfile(self, source, outputfile):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(source, outputfile)
        while left > 0:
            chunk = source.read(min(1 << 16, left))
            if not chunk:
                break
            try:
                outputfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):  # the player moved on
                break
            left -= len(chunk)

    def log_message(self, *a):
        pass


ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8765)
args = ap.parse_args()
root = Path(__file__).resolve().parents[1]
handler = partial(RangeHandler, directory=str(root))
print(f"http://127.0.0.1:{args.port}/results/runs/dev06b/understanding/index.html", flush=True)
ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()
