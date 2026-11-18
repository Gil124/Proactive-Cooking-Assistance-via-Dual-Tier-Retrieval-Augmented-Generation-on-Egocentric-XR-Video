"""E45: several frame encoders at once for FU9's step head (k2/EXPERIMENTS.md E45). No API; CPU.

At the 1 fps times of data/emb1/siglip2_so400m, concatenates unit-norm features of the listed encoders
(others matched by nearest time, ≤ 0.6 s) → data/emb1/cat_{names}/{v}.npz, for `fu9_soft.py cat_{names}`.
Usage: uv run python scripts/fusion/e45_concat.py siglip2_so400m dinov2_l14 qwen3vl_emb2b
"""
import sys
from pathlib import Path

import numpy as np

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
SHORT = {"siglip2_so400m": "sig", "dinov2_l14": "dino", "qwen3vl_emb2b": "qwen"}
encs = sys.argv[1:]
out = Path("data/emb1") / ("cat_" + "_".join(SHORT.get(e, e) for e in encs))
out.mkdir(parents=True, exist_ok=True)
for v in DEV:
    T = np.load(f"data/emb1/{encs[0]}/{v}.npz")["t"]
    parts = []
    for e in encs:
        z = np.load(f"data/emb1/{e}/{v}.npz")
        X = z["e"].astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-8
        k = np.abs(z["t"][None, :] - T[:, None]).argmin(1)
        assert np.abs(z["t"][k] - T).max() <= 0.6, (v, e)  # 16_3: 18 of 2461 seconds sit 0.50 s from a Qwen frame
        parts.append(X[k])
    np.savez(out / f"{v}.npz", t=T, e=np.hstack(parts).astype(np.float16))
print(out)
