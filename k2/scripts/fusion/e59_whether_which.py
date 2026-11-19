"""E59: whether a step is happening from the classifier pair, which step from the pair and K1's example frames
(k2/EXPERIMENTS.md E59). No API; CPU.

P(other) = E57 pair's (data/e44_post/e57_sig_dino); step part = normalised geometric mean of the pair's step part and
the RAG head's (data/e44_post/qwen3vl_emb2b_b, E44c; matched to SigLIP 2's seconds within 0.6 s), times 1 - P(other).
Writes data/e44_post/e59_ww/{v}.npz; score with E58=3 E56B=1|2 scripts/fusion/e56_matched.py.
Usage: uv run python scripts/fusion/e59_whether_which.py   (E60: E59_WHICH=siglip2_so400m_b E59_OUT=data/e44_post/e60_frames)
"""
import os
from pathlib import Path

import numpy as np

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
OUT = Path(os.environ.get("E59_OUT", "data/e44_post/e59_ww"))
WHICH = os.environ.get("E59_WHICH", "qwen3vl_emb2b_b")  # E60: SigLIP 2 frames (_b) or K1 phrases (_a)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        a = np.load(f"data/e44_post/e57_sig_dino/{v}.npz")
        r = np.load(f"data/e44_post/{WHICH}/{v}.npz")
        assert list(a["classes"]) == list(r["classes"]) and a["classes"][-1] == "other"
        k = np.abs(r["t"][None, :] - a["t"][:, None]).argmin(1)
        assert np.abs(r["t"][k] - a["t"]).max() <= 0.6, v
        A, R = a["P"], r["P"][k]
        S = np.sqrt(np.clip(A[:, :-1] / A[:, :-1].sum(1, keepdims=True), 1e-6, 1) *
                    np.clip(R[:, :-1] / R[:, :-1].sum(1, keepdims=True), 1e-6, 1))
        S /= S.sum(1, keepdims=True)
        P = np.concatenate([S * (1 - A[:, -1:]), A[:, -1:]], 1)
        np.savez(OUT / f"{v}.npz", t=a["t"], P=P, classes=a["classes"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
