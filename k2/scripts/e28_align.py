"""E28 step 1: align CaptainCook4D HoloLens 2 camera pose with the GoPro video (Notes/20).

The release's `sync` pose is "time aligned with the GoPro", but head rotation speed (pose) and
image motion (GoPro frame difference) peak together only after a shift of 1–2 s. Per window of
120 s, find the shift (±60 s, 0.5 s steps) with the best correlation; reports the offset and drift.
Writes results/e28_align.json: {video: [[window_start_s, offset_s, corr], ...]}.
Usage: uv run python scripts/e28_align.py 22_137 16_44
"""
import json
import sys

import cv2
import numpy as np

sys.path.insert(0, "src")
from k2_bench import hololens  # noqa: E402

FPS, STEP, WIN = 29.97002997, 15, 240  # 2 Hz samples, 120 s windows


def series(vid):
    d = hololens.load(vid, "pv_pose")
    P = np.array([d[i][1] for i in range(len(d))])
    ok = np.abs(P).sum((1, 2)) > 0
    R = P[:, :3, :3]
    h = []
    for i in range(STEP, len(d), STEP):
        if ok[i] and ok[i - STEP]:
            M = R[i] @ R[i - STEP].T
            h.append(np.degrees(np.arccos(np.clip((np.trace(M) - 1) / 2, -1, 1))))
        else:
            h.append(np.nan)
    cap, prev, g, k = cv2.VideoCapture(f"data/review_video/{vid}.mp4"), None, [], 0
    while True:
        ok_f, f = cap.read()
        if not ok_f:
            break
        if k % STEP == 0:
            x = cv2.cvtColor(cv2.resize(f, (64, 36)), cv2.COLOR_BGR2GRAY).astype(float)
            g.append(np.nan if prev is None else np.abs(x - prev).mean())
            prev = x
        k += 1
    return np.array(h), np.array(g[1:])


def best_lag(h, g, start):
    out = []
    for lag in range(-120, 121):  # GoPro sample j + lag ↔ HoloLens sample j
        j0 = start
        a = h[j0:j0 + WIN]
        b = g[j0 + lag:j0 + lag + WIN] if j0 + lag >= 0 else np.array([])
        m = min(len(a), len(b))
        if m < WIN // 2:
            continue
        a, b = a[:m], b[:m]
        msk = ~np.isnan(a) & ~np.isnan(b)
        if msk.sum() > 60:
            out.append((np.corrcoef(a[msk], b[msk])[0, 1], lag / 2))
    return max(out) if out else (np.nan, np.nan)


res = {}
for vid in sys.argv[1:]:
    h, g = series(vid)
    rows = []
    for s in range(0, len(h) - WIN // 2, WIN // 2):
        r, off = best_lag(h, g, s)
        rows.append([s / 2, off, round(float(r), 3)])
        print(vid, f"window {s / 2:5.0f} s: GoPro = HoloLens + {off:+.1f} s (r = {r:.2f})")
    res[vid] = rows
json.dump(res, open("results/e28_align.json", "w"), indent=1)
