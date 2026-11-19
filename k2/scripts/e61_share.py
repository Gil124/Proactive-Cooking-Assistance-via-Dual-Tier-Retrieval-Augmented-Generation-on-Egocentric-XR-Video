"""E61: do the live encoder pair (SigLIP 2 + DINOv2) and K2's observer slow each other on the Mac's GPU? (k2/EXPERIMENTS.md E61)

encoders [OUT]: SigLIP 2 + DINOv2 on 16_3's 1 fps frames (first 300 s), paced to one frame per wall-clock second; writes
data/e61/{OUT}.npz (ms per frame, lateness). score: reads both and the two observer runs -> results/e61_share.md.
Usage: uv run python scripts/e61_share.py encoders alone|shared | score
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

V, SECONDS = "16_3", 300
OUT = Path("data/e61")


def encoders(arm):
    import torch
    sys.path.insert(0, "src")
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    enc = [load_model("siglip2_so400m", "mps"), load_model("dinov2_l14", "mps")]
    frames = [f for _, f in sample_frames(captaincook4d.video_path(V), 1.0, SECONDS)]
    for m in enc:  # warm-up, not timed
        m.observe(frames[0])
    OUT.mkdir(parents=True, exist_ok=True)
    ms, late = [], []
    t0 = time.perf_counter()
    for i, f in enumerate(frames):
        wait = t0 + i - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        late.append(-wait)
        a = time.perf_counter()
        for m in enc:
            m.observe(f)
        torch.mps.synchronize()
        ms.append((time.perf_counter() - a) * 1000)
    np.savez(OUT / f"{arm}.npz", ms=np.array(ms), late=np.array(late))
    print(arm, f"median {np.median(ms):.0f} ms, p95 {np.percentile(ms, 95):.0f} ms", flush=True)


def score():
    L = ["# E61 — live encoder pair and K2's observer on one Mac GPU (16_3, first 300 s)", "",
         "| Arm | observer call ms: median / p95 (calls) | encoders ms per 1 fps frame: median / p95 | frames > 1 s late |",
         "|---|---|---|---|"]
    obs = {}
    for arm in ("alone", "shared"):
        f = Path(f"data/runs/e61_{arm}/qwen35_4b_mlx4/{V}.jsonl")
        c = [r["ms"] for r in map(json.loads, open(f)) if r.get("called")] if f.exists() else []
        obs[arm] = c
    enc = {a: np.load(OUT / f"{a}.npz") for a in ("alone", "shared") if (OUT / f"{a}.npz").exists()}
    for name, o, e in (("observer alone", "alone", None), ("encoders alone", None, "alone"), ("both at once", "shared", "shared")):
        c = obs.get(o, []) if o else []
        z = enc.get(e) if e else None
        L.append(f"| {name} | " + (f"{np.median(c):.0f} / {np.percentile(c, 95):.0f} ({len(c)})" if c else "–") + " | " +
                 (f"{np.median(z['ms']):.0f} / {np.percentile(z['ms'], 95):.0f}" if z is not None else "–") + " | " +
                 (f"{(z['late'] > 1).mean():.0%}" if z is not None else "–") + " |")
    if obs["alone"] and obs["shared"] and "shared" in enc:
        rise = np.median(obs["shared"]) / np.median(obs["alone"]) - 1
        p95 = np.percentile(enc["shared"]["ms"], 95)
        L += ["", f"Observer median call time {rise:+.0%} when shared; encoder p95 {p95:.0f} ms when shared.",
              f"Rule (EXPERIMENTS.md E61, fixed before): share if encoder p95 ≤ 1000 ms and observer rise ≤ 25 % → "
              f"{'met' if p95 <= 1000 and rise <= 0.25 else 'not met'}."]
    Path("results/e61_share.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    encoders(sys.argv[2]) if sys.argv[1] == "encoders" else score()
