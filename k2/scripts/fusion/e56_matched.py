"""E56: fused heads compared at matched false steps (k2/EXPERIMENTS.md E56). No API; CPU.

The `other` column of saved per-second posteriors is multiplied by γ before FU9's DAG lag 32 s tracker (β = 1).
Per held-out video, γ is chosen on the other 13: most K1-step calls right with false steps ≤ 11.4 %.
Writes results/fusion/e56_matched.md and e56_gamma.json (chosen γ per head and video). Needs data/e44_post/lovo_{siglip2_so400m,cat_sig_dino_qwen} and e54_late3.
Usage: uv run python scripts/fusion/e56_matched.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
W = os.environ.get("E56B") == "2"  # E56b, reported only: lag 32 s with the wider grid
B = os.environ.get("E56B") == "1"  # E56b: online tracker, wider grid, SigLIP 2's online false-step rate
GAMMAS = (0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0) if B or W else (0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0)
FP_MAX = 0.090 if B else 0.114
LAG = 0 if B else F9.LAG
STEM = "e56b_online" if B else ("e56b_lag32_wide" if W else "e56_matched")
HEADS = {"SigLIP 2 lovo (reference)": "lovo_siglip2_so400m", "joined features (E45)": "lovo_cat_sig_dino_qwen",
         "late fusion (E54)": "e54_late3"}
if os.environ.get("E58") == "4":  # E60: the split at the pair's cost
    HEADS = {"SigLIP 2 lovo (reference)": "lovo_siglip2_so400m", "late SigLIP 2 + DINOv2 (E57)": "e57_sig_dino",
             "which from SigLIP 2 frame prototypes (E60)": "e60_frames", "which from K1 phrases, SigLIP 2 text (E60)": "e60_text"}
    STEM = "e60_" + STEM
elif os.environ.get("E58") == "3":  # E59: whether from the pair, which from pair · RAG head
    HEADS = {"SigLIP 2 lovo (reference)": "lovo_siglip2_so400m", "late SigLIP 2 + DINOv2 (E57)": "e57_sig_dino",
             "late fusion, three heads (E54)": "e54_late3", "whether pair × which pair · RAG (E59)": "e59_ww"}
    STEM = "e59_" + STEM
elif os.environ.get("E58") == "2":  # E58b: retrieval heads, log γ grid
    HEADS = {"SigLIP 2 lovo (reference)": "lovo_siglip2_so400m", "late SigLIP 2 + DINOv2 (E57)": "e57_sig_dino"}
    HEADS.update({d: d for d in ("siglip2_so400m_a", "siglip2_so400m_b", "siglip2_so400m_c", "siglip2_so400m_b2",
                                 "clip_l14_b", "clip_l14_b2", "qwen3vl_emb2b_b", "qwen3vl_emb2b_b2")})
    GAMMAS = tuple(float(f"{g:.3g}") for g in np.logspace(-3, 3, 25))
    STEM = "e58b_" + STEM
elif os.environ.get("E58"):  # E58: earlier heads re-scored (screen)
    HEADS = {"SigLIP 2 lovo (reference)": "lovo_siglip2_so400m", "late SigLIP 2 + DINOv2 (E57)": "e57_sig_dino"}
    HEADS.update({d: d for d in ("lovo_dinov2_l14", "lovo_qwen3vl_emb2b", "tcn_siglip2_so400m", "tcn_cat_sig_dino_qwen",
                                 "siglip2_so400m_a", "siglip2_so400m_b", "siglip2_so400m_c", "siglip2_so400m_b2",
                                 "clip_l14_b", "clip_l14_b2", "qwen3vl_emb2b_b", "qwen3vl_emb2b_b2", "e51_seg", "e51_smooth5")})
    STEM = "e58_" + STEM
if os.environ.get("E57"):  # E57: cheap pairs, late fusion
    HEADS.update({"late SigLIP 2 + DINOv2 (E57)": "e57_sig_dino", "late SigLIP 2 + Qwen3-VL (E57)": "e57_sig_qwen"})
    STEM = "e57_" + STEM
LABS = STEPS + ["bg"]
OTHER = LABELS.index("other")


def outcomes(P, v):
    """(K1 right, K1 n, false steps, non-K1 n) at FU2's non-error calls of v."""
    t = np.array([r["t"] for r in F9.data[v][0]])
    S, post = F9.track(P, F9.stay_fit([u for u in DEV if u != v]), 1.0, LAG)
    marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1)
    ok = n = fp = nb = 0
    for r in (x for x in F9.f3.rows if x["v"] == v and x["kind"] != "error"):
        est = LABS[marg[max(int(np.searchsorted(t, r["t"], side="right")) - 1, 0)].argmax()]
        if r["truth"] in STEPS:
            n += 1
            ok += est == r["truth"]
        else:
            nb += 1
            fp += est != "bg"
    return np.array([ok, n, fp, nb])


def main():
    F9.f3.P_START = F9.P_START_S
    L = [f"# {'E56b' if B else 'E56'} — fused heads at matched false steps (DAG {'online' if B else 'lag 32 s'}, β = 1)", "",
         f"`other` emission × γ, γ chosen per held-out video on the other 13 (most K1-step calls right with false steps "
         f"≤ {FP_MAX:.1%}); γ grid {GAMMAS}.", "",
         "| Head | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |",
         "|---|---|---|---|---|"]
    curves, chosen = [], {}
    for name, d in HEADS.items():
        O = {}
        for v in DEV:
            z = np.load(f"data/e44_post/{d}/{v}.npz")
            t = np.array([r["t"] for r in F9.data[v][0]])
            k = np.abs(z["t"][None, :] - t[:, None]).argmin(1)  # E58: heads on Qwen's time grid
            assert np.abs(z["t"][k] - t).max() <= 0.6, (d, v)
            P = z["P"][k]
            for g in GAMMAS:
                Q = P.copy()
                Q[:, OTHER] *= g
                O[v, g] = outcomes(Q, v)
            print(name, v, flush=True)
        tot, gs = np.zeros(4), []
        for v in DEV:
            best, gb = -1, 1.0
            for g in GAMMAS:
                s = sum(O[u, g] for u in DEV if u != v)
                if s[2] / s[3] <= FP_MAX and s[0] / s[1] > best:
                    best, gb = s[0] / s[1], g
            gs.append(gb)
            chosen.setdefault(d, {})[v] = gb
            tot += O[v, gb]
        one = sum(O[v, 1.0] for v in DEV)
        L.append(f"| {name} | {one[0] / one[1]:.1%} / {one[2] / one[3]:.1%} | {np.median(gs)} ({min(gs)}–{max(gs)}) | "
                 f"{tot[0] / tot[1]:.1%} ({int(tot[0])} / {int(tot[1])}) | {tot[2] / tot[3]:.1%} ({int(tot[2])} / {int(tot[3])}) |")
        curves.append(f"| {name} | " + " | ".join(
            f"{s[0] / s[1]:.1%} / {s[2] / s[3]:.1%}" for s in (sum(O[v, g] for v in DEV) for g in GAMMAS)) + " |")
    L += ["", "Pooled curve over γ (all videos; K1-step calls right / false steps), for reading only:", "",
          "| Head | " + " | ".join(f"γ = {g}" for g in GAMMAS) + " |", "|---|" + "---|" * len(GAMMAS)] + curves
    L += ["", ("Rule (EXPERIMENTS.md E56b, fixed before): adopt online late fusion + γ if right ≥ 50.4 % with false steps ≤ 12.0 %; "
           "if SigLIP 2 + γ also reaches 50.4 %, the gain is γ's.") if B else
          ("Rule (EXPERIMENTS.md E56, fixed before): adopt a fused head + γ if right ≥ 63.6 % with false steps ≤ 14.4 %; "
           "if SigLIP 2 + γ also reaches 63.6 %, the gain is γ's.")]
    json.dump(chosen, open(f"results/fusion/{STEM}_gamma.json" if B or W else "results/fusion/e56_gamma.json", "w"), indent=1)  # per-video γ, for the blind page
    Path(f"results/fusion/{STEM}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
