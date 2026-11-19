"""E63: video bootstrap of the matched-false-step gains (k2/EXPERIMENTS.md E63). No API; CPU.

Per video, the outcomes at the γ chosen leave one out (results/fusion/e57_e56b_*_gamma.json, e59_e56b_*_gamma.json; lag 32 from
the wide-grid runs) are re-computed with e56_matched.outcomes; 10,000 resamples of the 14 videos (seed 0) give a 95 % interval
for each difference in pooled K1-step calls right. Writes results/fusion/e63_bootstrap.md.
Usage: uv run python scripts/fusion/e63_bootstrap.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ.pop("E56B", None)
sys.argv = [sys.argv[0]]
sys.path.insert(0, "scripts/fusion")
import e56_matched as M  # noqa: E402

F9, DEV, OTHER = M.F9, M.DEV, M.OTHER
HEADS = {"SigLIP 2": "lovo_siglip2_so400m", "pair (E57)": "e57_sig_dino", "three heads (E54)": "e54_late3", "E59": "e59_ww"}
PAIRS = [("pair (E57)", "SigLIP 2"), ("three heads (E54)", "SigLIP 2"), ("E59", "three heads (E54)"), ("E59", "pair (E57)")]


def gammas(mode):
    g = json.load(open(f"results/fusion/e57_e56b_{mode}_gamma.json"))
    g.update(json.load(open(f"results/fusion/e59_e56b_{mode}_gamma.json")))
    return g


def main():
    F9.f3.P_START = F9.P_START_S
    L = ["# E63 — video bootstrap of the matched-false-step gains", "",
         "Outcomes per video at the γ chosen leave one out (E57 / E59 runs; lag 32 from the wide grid). 10,000 resamples of the "
         "14 videos, seed 0; difference in pooled K1-step calls right.", ""]
    rng = np.random.default_rng(0)
    B = rng.integers(0, len(DEV), size=(10000, len(DEV)))
    for mode, lag in (("online", 0), ("lag32_wide", F9.LAG)):
        M.LAG = lag
        g = gammas(mode)
        O = {}
        for name, d in HEADS.items():
            for i, v in enumerate(DEV):
                P = np.load(f"data/e44_post/{d}/{v}.npz")["P"].copy()
                P[:, OTHER] *= g[d][v]
                O[name, i] = M.outcomes(P, v)
        L += [f"## {'Online' if lag == 0 else 'Lag 32 s'}", "",
              "| Head | K1-step calls right | false steps |", "|---|---|---|"]
        for name in HEADS:
            s = sum(O[name, i] for i in range(len(DEV)))
            L.append(f"| {name} | {s[0] / s[1]:.1%} ({int(s[0])} / {int(s[1])}) | {s[2] / s[3]:.1%} |")
        L += ["", "| Difference | pooled | 95 % interval (videos resampled) | videos better / worse / tied | robust (interval excludes 0) |",
              "|---|---|---|---|---|"]
        for a, b in PAIRS:
            A = np.array([O[a, i] for i in range(len(DEV))])
            Bm = np.array([O[b, i] for i in range(len(DEV))])
            diff = A[:, 0].sum() / A[:, 1].sum() - Bm[:, 0].sum() / Bm[:, 1].sum()
            bs = A[B, 0].sum(1) / A[B, 1].sum(1) - Bm[B, 0].sum(1) / Bm[B, 1].sum(1)
            lo, hi = np.percentile(bs, [2.5, 97.5])
            pv = A[:, 0] / np.maximum(A[:, 1], 1) - Bm[:, 0] / np.maximum(Bm[:, 1], 1)
            L.append(f"| {a} − {b} | {diff * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | "
                     f"{(pv > 0).sum()} / {(pv < 0).sum()} / {(pv == 0).sum()} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
        L.append("")
    L += ["Rule (EXPERIMENTS.md E63, fixed before): a gain is robust if its 95 % interval excludes 0; verdicts are unchanged."]
    Path("results/fusion/e63_bootstrap.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
