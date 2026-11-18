"""E42 (2): linear truth probe on the 4B's hidden states (k2/EXPERIMENTS.md E42). No API; CPU.

Reads data/e42/states.npz (scripts/e42_probe_states.py) and the local judge's verdicts. Per line
(action, food) and layer: standardise, logistic (L2, C = 0.01, class-balanced), leave one video out;
AUROC of the held-out scores for "wrong", bootstrap 95 % CI; shuffled-label control (within video,
20 seeds); the E32b filter (drop the 20 % highest-scored). Writes results/e42_probe.md.
Usage: uv run python scripts/e42_probe.py
"""
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

Z = np.load("data/e42/states.npz")
meta = json.loads(str(Z["meta"]))
J = {r["key"]: r for r in map(json.loads, open("data/e20/judgments_dev38_clean_qwen35_4b_mlx4_author_Lqwen359bmlx4bit.jsonl"))}
LAYERS = ["8", "16", "24", "norm"]


def rows(line):
    """One row per judged segment (a call opening two segments is used for both, as E32b)."""
    X, y, g, ok = [], [], [], []
    for k, m in enumerate(meta):
        for key in m["segs"]:
            X.append(k)
            y.append(J[key]["judge"][line] == "wrong")
            g.append(m["vid"])
            ok.append(m[f"n_{line}"] > 0)
    return np.array(X), np.array(y), np.array(g), np.array(ok)


def lovo(F, y, g):
    s = np.zeros(len(y))
    for v in np.unique(g):
        tr, te = g != v, g == v
        if y[tr].all() or not y[tr].any():
            s[te] = 0.5
            continue
        sc = StandardScaler().fit(F[tr])
        clf = LogisticRegression(C=0.01, class_weight="balanced", max_iter=2000).fit(sc.transform(F[tr]), y[tr])
        s[te] = clf.decision_function(sc.transform(F[te]))
    return s


def ci(y, s, rng):
    a = []
    for _ in range(1000):
        i = rng.integers(0, len(y), len(y))
        if y[i].any() and not y[i].all():
            a.append(roc_auc_score(y[i], s[i]))
    return np.percentile(a, [2.5, 97.5])


def main():
    rng = np.random.default_rng(0)
    L = ["# E42 — truth probe on Qwen3.5 4B hidden states (K2 v3, `dev38_clean`, local judge)", "",
         "Leave one video out; AUROC > 0.5 = higher probe score on notes the judge calls wrong. "
         "Primary (fixed before): action, layer 16. Rule: AUROC ≥ 0.65 with CI lower end > 0.5.", "",
         "| Line | Layer | n (wrong) | AUROC | 95 % CI | shuffled labels (mean, max of 20) | wrong among kept after dropping top 20 % |",
         "|---|---|---|---|---|---|---|"]
    for line in ("action", "food"):
        idx, y, g, ok = rows(line)
        idx, y, g = idx[ok], y[ok], g[ok]
        for lay in LAYERS:
            F = Z[f"{line}_{lay}"].astype(np.float32)[idx]
            s = lovo(F, y, g)
            a = roc_auc_score(y, s)
            lo, hi = ci(y, s, rng)
            sh = []
            for seed in range(20):
                r = np.random.default_rng(seed)
                ys = y.copy()
                for v in np.unique(g):
                    m = g == v
                    ys[m] = r.permutation(ys[m])
                sh.append(roc_auc_score(ys, lovo(F, ys, g)))
            keep = s <= np.quantile(s, 0.8)
            L.append(f"| {line} | {lay} | {len(y)} ({y.sum()}) | {a:.2f} | {lo:.2f}–{hi:.2f} | "
                     f"{np.mean(sh):.2f}, {np.max(sh):.2f} | {y[keep].mean():.0%} (all {y.mean():.0%}) |")
            print(L[-1], flush=True)
    L += ["", "E32b (token confidence, same judge, run dev32b): action AUROC 0.45, food 0.26."]
    Path("results/e42_probe.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
