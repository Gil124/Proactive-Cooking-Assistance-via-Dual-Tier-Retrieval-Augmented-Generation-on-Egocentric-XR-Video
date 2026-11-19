"""E51: segment-level evidence for FU9's tracker, after VidParse's decoding (k2/EXPERIMENTS.md E51). No API; CPU.

FU9's lovo logistic head (unchanged) gives per-second posteriors; arms pool them before the tracker.
seg: change score c_t = 1 - cos(e_t, e_{t-1}) after a 3 s median filter; boundary where c_t > the 90th percentile
of the training videos' c (leave one video out); segments 3..32 s; each second gets its segment's normalised
geometric-mean posterior. smooth5 (control): centred 5 s geometric mean. Writes data/e44_post/e51_{arm}/{v}.npz
for `fu9_soft.py siglip2_so400m post:data/e44_post/e51_{arm}`.
Usage: uv run python scripts/fusion/e51_segments.py siglip2_so400m
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter

ENC = sys.argv[1]
sys.argv = [sys.argv[0], ENC, "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402  (per-second gold, FU9's LABELS, the lovo head)

LABELS, DEV = F9.LABELS, F9.DEV
Q, MIN_S, MAX_S, W = 0.9, 3, 32, 5


def change(X):
    c = np.r_[0.0, 1 - (X[1:] * X[:-1]).sum(1)]
    return median_filter(c, size=3, mode="nearest")


def segments(c, thr):
    cuts = [0]
    for t in range(1, len(c)):
        if (c[t] > thr and t - cuts[-1] >= MIN_S) or t - cuts[-1] >= MAX_S:
            cuts.append(t)
    return list(zip(cuts, cuts[1:] + [len(c)]))


def geo(P):
    g = np.exp(np.log(np.clip(P, 1e-6, 1)).mean(0))
    return g / g.sum()


def main():
    P = F9.heads()
    C = {v: change(F9.data[v][1]) for v in DEV}
    out = {a: Path(f"data/e44_post/e51_{a}") for a in ("seg", "smooth5")}
    for d in out.values():
        d.mkdir(parents=True, exist_ok=True)
    lens = []
    for v in DEV:
        t = np.array([r["t"] for r in F9.data[v][0]])
        thr = np.quantile(np.concatenate([C[u] for u in DEV if u != v]), Q)
        S = np.empty_like(P[v])
        for a, b in segments(C[v], thr):
            S[a:b] = geo(P[v][a:b])
            lens.append(b - a)
        M = np.stack([geo(P[v][max(0, i - W // 2):i + W // 2 + 1]) for i in range(len(P[v]))])
        for a, X in (("seg", S), ("smooth5", M)):
            np.savez(out[a] / f"{v}.npz", t=t, P=X, classes=np.array(LABELS))
        print(v, "done", flush=True)
    print(f"segments: {len(lens)}, median {np.median(lens):.0f} s, at the 32 s cap {np.mean(np.array(lens) == MAX_S):.0%}")


if __name__ == "__main__":
    main()
