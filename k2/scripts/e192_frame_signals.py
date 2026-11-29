"""E192 step 1: per-frame signals for look-schedule research (k2/EXPERIMENTS.md E192). No API; Mac (MPS for DINOv2).

For each HD-EPIC dev video (448 × 448, 4 fps): t, SSIM to the previous frame (grey, 160 px, as config/gate.yaml),
DINOv2-small CLS embedding (float16, L2-normalised), and mean optical-flow magnitude (Farneback, grey 160 px).
Writes data/e185/signals/V.npz. Usage: uv run python scripts/e192_frame_signals.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, SMALL, videos  # noqa: E402
from k2_bench.gate import _ClsEncoder, _ssim_grey  # noqa: E402
from k2_bench.paths import load_config  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402


def grey(f, w=160):
    return cv2.cvtColor(cv2.resize(f, (w, int(f.shape[0] * w / f.shape[1]))), cv2.COLOR_RGB2GRAY)


def main():
    cfg = load_config("gate")
    enc = _ClsEncoder(cfg["depth"]["encoder"], "mps")
    for v in videos():
        out = OUT / "signals" / f"{v}.npz"
        if out.exists():
            continue
        ts, ss, es, fl, prev = [], [], [], [], None
        for t, f in sample_frames(SMALL / f"{v}.mp4", 4.0):
            g = grey(f)
            ts.append(t)
            ss.append(1.0 if prev is None else _ssim_grey(prev[0], f, cfg["ssim"]["width"]))
            fl.append(0.0 if prev is None else float(np.linalg.norm(
                cv2.calcOpticalFlowFarneback(prev[1], g, None, 0.5, 3, 15, 3, 5, 1.2, 0), axis=2).mean()))
            es.append(enc(f).astype(np.float16))
            prev = (f, g)
        out.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out, t=np.array(ts), ssim=np.array(ss), flow=np.array(fl), emb=np.stack(es))
        print(v, len(ts), "frames", flush=True)


if __name__ == "__main__":
    main()
