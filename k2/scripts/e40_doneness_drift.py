"""E40: doneness as drift since the pour (k2/EXPERIMENTS.md E40). No VLM, no API, no labels beyond step times.

Reference = mean embedding of the first 5 s after `eggs_into_pan` starts; drift d(t) = 1 − cos(e_t, ref),
median over 9 s, for t in [pour, pour + 600 s]. Offline existence test: "done" = first t where d reaches
90 % of its max in the window; target = gold end of `cook`. Baseline: pour + mean cook duration (leave
one video out). Writes results/e40_doneness_drift.md (+ a plot of the curves).
Usage: uv run python scripts/e40_doneness_drift.py [encoder]
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.stats import spearmanr

ENC = sys.argv[1] if len(sys.argv) > 1 else "eupe_vitb16"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
WIN, REF, MED, FRAC = 600, 5, 9, 0.9

seg = {v: [] for v in DEV}
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        seg[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["label"], r["source_label"]))

cases = []
for v in DEV:
    pours = [s for s in seg[v] if s[2] == "eggs_into_pan"]
    cooks = [s for s in seg[v] if s[2] == "cook"]
    if not pours or not cooks:
        continue
    p0 = pours[0][0]
    after = [s for s in cooks if s[1] > p0]
    if not after:
        continue
    cases.append({"v": v, "pour": p0, "cook_end": max(s[1] for s in after), "cook_start": after[0][0],
                  "cook_label": after[0][3]})


def drift(v, p0):
    z = np.load(f"data/emb1/{ENC}/{v}.npz")
    t, e = z["t"], z["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    m = (t >= p0) & (t <= p0 + WIN)
    t, e = t[m], e[m]
    ref = e[t < p0 + REF].mean(0)
    ref /= np.linalg.norm(ref)
    d = median_filter(1 - e @ ref, size=MED, mode="nearest")
    return t - p0, d


for c in cases:
    c["t"], c["d"] = drift(c["v"], c["pour"])
    i = int(np.argmax(c["d"] >= FRAC * c["d"].max()))
    c["est"] = float(c["t"][i])
    c["true"] = c["cook_end"] - c["pour"]
for c in cases:
    others = [o["true"] for o in cases if o["v"] != c["v"]]
    c["base"] = float(np.mean(others))

err = np.array([abs(c["est"] - c["true"]) for c in cases])
berr = np.array([abs(c["base"] - c["true"]) for c in cases])
rho, pv = spearmanr([c["est"] for c in cases], [c["true"] for c in cases])
ok = np.median(err) <= 0.75 * np.median(berr) and rho >= 0.5
L = [f"# E40 — doneness as drift since the pour ({ENC})", "",
     f"{len(cases)} dev videos with a pour and a later cook step. Window {WIN} s, reference first {REF} s, "
     f"median {MED} s, done = first time drift ≥ {FRAC:.0%} of its window max.", "",
     "| | median abs error (s) | mean abs error (s) |", "|---|---|---|",
     f"| drift | {np.median(err):.0f} | {err.mean():.0f} |",
     f"| baseline (pour + mean cook duration, leave one out) | {np.median(berr):.0f} | {berr.mean():.0f} |", "",
     f"Spearman ρ(estimate, true cook end − pour) = {rho:.2f} (p = {pv:.2f}). "
     f"Rule (≤ 0.75 × baseline error and ρ ≥ 0.5): **{'met' if ok else 'not met'}**.", "",
     "| video | cook step | true end − pour (s) | drift estimate (s) | baseline (s) | drift at true end / max |",
     "|---|---|---|---|---|---|"]
for c in cases:
    k = int(np.searchsorted(c["t"], c["true"]).clip(0, len(c["d"]) - 1))
    L.append(f"| {c['v']} | {c['cook_label'][:40]} | {c['true']:.0f} | {c['est']:.0f} | {c['base']:.0f} | "
             f"{c['d'][k] / c['d'].max():.2f} |")
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(3, 5, figsize=(15, 8), sharex=True)
    for ax, c in zip(axs.flat, cases):
        ax.plot(c["t"], c["d"], lw=1.5, color="#3b6ea5")
        ax.axvline(c["true"], color="#444", lw=1, ls="--")
        ax.axvline(c["est"], color="#c0504d", lw=1)
        ax.set_title(c["v"], fontsize=9)
    for ax in axs.flat[len(cases):]:
        ax.axis("off")
    fig.supxlabel("seconds since the pour (dashed: gold cook end; red: drift estimate)")
    fig.supylabel("drift from the first 5 s")
    fig.tight_layout()
    fig.savefig(f"results/e40_doneness_drift_{ENC}.png", dpi=110)
    L += ["", f"Curves: `results/e40_doneness_drift_{ENC}.png`."]
except ImportError:
    pass
Path(f"results/e40_doneness_drift_{ENC}.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
