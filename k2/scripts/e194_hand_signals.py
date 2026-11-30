"""E194 step 1: hand-oriented per-frame signals (k2/EXPERIMENTS.md E194). CPU, no model.

For each HD-EPIC dev video (448 × 448, 4 fps), from Farneback flow on grey 160 px frames (as E192): residual motion
(mean |flow − median flow|: camera motion removed, roughly), residual motion in the hand zone (lower 50 %, middle 60 %
of the frame), and a 32 × 32 grey thumbnail (uint8) for local change against the last look.
Writes data/e185/signals_hand/V.npz. Usage: uv run python scripts/e194_hand_signals.py
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, SMALL, videos  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402


def main():
    for v in videos():
        out = OUT / "signals_hand" / f"{v}.npz"
        if out.exists():
            continue
        ts, res, hand, thumbs, prev = [], [], [], [], None
        for t, f in sample_frames(SMALL / f"{v}.mp4", 4.0):
            g = cv2.cvtColor(cv2.resize(f, (160, 160)), cv2.COLOR_RGB2GRAY)
            ts.append(t)
            thumbs.append(cv2.resize(g, (32, 32), interpolation=cv2.INTER_AREA))
            if prev is None:
                res.append(0.0)
                hand.append(0.0)
            else:
                fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                r = np.linalg.norm(fl - np.median(fl.reshape(-1, 2), axis=0), axis=2)
                res.append(float(r.mean()))
                hand.append(float(r[80:, 32:128].mean()))
            prev = g
        out.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out, t=np.array(ts), residual=np.array(res), hand=np.array(hand), thumb=np.stack(thumbs))
        print(v, len(ts), "frames", flush=True)


if __name__ == "__main__":
    main()
