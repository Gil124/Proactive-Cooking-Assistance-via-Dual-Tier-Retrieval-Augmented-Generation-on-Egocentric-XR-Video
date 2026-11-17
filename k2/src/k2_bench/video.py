from __future__ import annotations

import subprocess
from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np


def sample_frames(path: Path, fps: float, max_seconds: float | None = None
                  ) -> Iterator[tuple[float, np.ndarray]]:
    """Yield (t, RGB frame) at `fps`, by decoding in order (seeking is unreliable on mp4)."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise FileNotFoundError(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = 1.0 / fps
    next_t = 0.0
    i = 0
    try:
        while True:
            ok = cap.grab()
            if not ok:
                break
            t = i / src_fps
            i += 1
            if max_seconds is not None and t > max_seconds:
                break
            if t + 1e-6 < next_t:
                continue
            ok, bgr = cap.retrieve()
            if not ok:
                break
            next_t += step
            yield t, cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    finally:
        cap.release()


class Mp4Writer:
    """H.264 MP4 through ffmpeg, playable in browsers (OpenCV's mp4v is not)."""

    def __init__(self, path: Path, width: int, height: int, fps: float):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{width}x{height}", "-r", f"{fps}", "-i", "-", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "23",
             "-movflags", "+faststart", str(path)],
            stdin=subprocess.PIPE)

    def write(self, frame_rgb: np.ndarray) -> None:
        self.proc.stdin.write(np.ascontiguousarray(frame_rgb).tobytes())

    def close(self) -> None:
        self.proc.stdin.close()
        self.proc.wait()
