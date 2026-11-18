"""E46c: is the TCN's per-second gain recipe timing? Train on one egg recipe, test on the other (k2/EXPERIMENTS.md E46c).

Per-second argmax on K1-step seconds (and class-balanced over the 7 steps) for FU9's logistic head and E46's
TCN (same settings), each trained on all dev videos of recipe 16 and tested on recipe 22, and the reverse.
No API; CPU. Writes results/fusion/e46c_cross_recipe.md.
Usage: uv run python scripts/fusion/e46c_cross_recipe.py siglip2_so400m
"""
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

import e46_tcn as E  # noqa: E402  (sets sys.argv for fu9_soft)

F9, LABELS, STEPS, DEV = E.F9, E.LABELS, E.STEPS, E.DEV
y = {u: np.array([LABELS.index(r["gold"] if r["gold"] in STEPS else "other") for r in F9.data[u][0]]) for u in DEV}


def logistic(v, tr):
    X = np.concatenate([F9.data[u][1] for u in tr])
    sc = StandardScaler().fit(X)
    clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(X), np.concatenate([y[u] for u in tr]))
    p = clf.predict_proba(sc.transform(F9.data[v][1]))
    return np.stack([p[:, list(clf.classes_).index(k)] if k in clf.classes_ else np.zeros(len(p)) for k in range(len(LABELS))], 1)


def main():
    L = [f"# E46c — train on one egg recipe, test on the other ({E.ENC})", "",
         "| Train → test | head | per-second argmax, K1-step seconds | balanced over the 7 steps |", "|---|---|---|---|"]
    for a, b in (("16", "22"), ("22", "16")):
        tr = [u for u in DEV if u.startswith(a)]
        te = [u for u in DEV if u.startswith(b)]
        for name, f in (("logistic (FU9)", lambda v: logistic(v, tr)), ("TCN (E46)", lambda v: E.run(v, tr)[0])):
            pr = np.concatenate([f(v).argmax(1) for v in te])
            g = np.concatenate([y[v] for v in te])
            m = g < len(STEPS)
            bal = np.mean([(pr[g == k] == k).mean() for k in range(len(STEPS)) if (g == k).any()])
            L.append(f"| {a} → {b} | {name} | {(pr[m] == g[m]).mean():.1%} ({(pr[m] == g[m]).sum()} / {m.sum()}) | {bal:.1%} |")
            print(L[-1], flush=True)
    L += ["", "Rule (EXPERIMENTS.md E46c, fixed before): the TCN's gain is not only recipe timing if, in both directions, "
          "TCN per-second argmax ≥ logistic + 5 points (E46 within-recipe: + 9)."]
    Path("results/fusion/e46c_cross_recipe.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
