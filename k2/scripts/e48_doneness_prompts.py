"""E48: doneness from text prompts on the pan crop, after Kawaharazuka et al. [T185] (k2/EXPERIMENTS.md E48). No API; CPU.

SigLIP 2 image embeddings of E40b's pan crops (data/e40b/{v}.npz) and of the whole frame (data/emb1, control)
scored against fixed prompt pairs (cooked − raw cosine, mean over pairs, no weights fitted), median over 9 s.
Within-cook trend = Spearman ρ(time, score) over [pour + 5 s, cook end], as E40b. Writes results/e48_doneness_prompts.md.
Usage: uv run python scripts/e48_doneness_prompts.py
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.stats import spearmanr

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e40b_pan_drift import REF, cases  # noqa: E402
from k2_bench.models import load_model  # noqa: E402

PAIRS = [("a photo of raw liquid beaten eggs in a frying pan", "a photo of cooked set scrambled eggs in a frying pan"),
         ("runny raw egg", "fully cooked firm egg"),
         ("a pan of uncooked egg mixture", "a pan of done, fluffy cooked eggs")]


def main():
    m = load_model("siglip2_so400m", "cpu")
    T = m.embed_text([p for pair in PAIRS for p in pair]).astype(np.float32)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    raw, done = T[0::2], T[1::2]

    def score(X):
        ok = ~np.isnan(X).any(1)
        X = X / np.linalg.norm(np.where(ok[:, None], X, 1), axis=1, keepdims=True)
        s = ((X @ done.T) - (X @ raw.T)).mean(1)
        return ok, s

    rows = {"whole frame (control)": [], "pan crop (primary)": []}
    per = []
    for c in cases():
        f = Path(f"data/e40b/{c['v']}.npz")
        if not f.exists():
            continue
        z = np.load(f)
        w = np.load(f"data/emb1/siglip2_so400m/{c['v']}.npz")
        sel = np.isin(w["t"], z["t"])
        true = c["cook_end"] - c["pour"]
        r = {"v": c["v"]}
        for name, (t, X) in (("whole frame (control)", (w["t"][sel], w["e"][sel].astype(np.float32))),
                             ("pan crop (primary)", (z["t"], z["siglip"].astype(np.float32)))):
            ok, s = score(X)
            t, s = t[ok] - c["pour"], median_filter(s[ok], size=9, mode="nearest")
            k = (t >= REF) & (t <= true)
            rho = spearmanr(t[k], s[k])[0] if k.sum() > 5 else np.nan
            rows[name].append(rho)
            r[name] = rho
        per.append(r)
    ctrl = np.array(rows["whole frame (control)"])
    L = ["# E48 — doneness from text prompts (SigLIP 2, after T185)", "",
         f"{len(per)} dev videos (E40's cases); prompt pairs: " + "; ".join(f"“{a}” → “{b}”" for a, b in PAIRS), "",
         "| Features | median within-cook ρ | videos ρ ≥ 0.5 | median ρ − whole frame |", "|---|---|---|---|"]
    for name, v in rows.items():
        v = np.array(v)
        L.append(f"| {name} | {np.nanmedian(v):.2f} | {int(np.nansum(v >= 0.5))} / {len(v)} | {np.nanmedian(v - ctrl):+.2f} |")
    L += ["", "| video | " + " | ".join(rows) + " |", "|---|" + "---|" * len(rows)]
    L += [f"| {r['v']} | " + " | ".join(f"{r[n]:.2f}" for n in rows) + " |" for r in per]
    L += ["", "Rule (EXPERIMENTS.md E48, fixed before): pan crop median ρ ≥ 0.5, ≥ 8 of 13 at ρ ≥ 0.5, and ≥ whole frame + 0.2."]
    Path("results/e48_doneness_prompts.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
