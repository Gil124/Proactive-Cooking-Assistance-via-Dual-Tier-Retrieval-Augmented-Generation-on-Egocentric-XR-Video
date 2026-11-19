"""E53: one round of self-training on the held-out video's own frames (k2/EXPERIMENTS.md E53). No API; CPU.

Per held-out video: FU9's lovo logistic head; DAG lag 32 s (β = 1) marginals; seconds with top marginal ≥ 0.9 become
pseudo-labels (bg → `other`); the head is refit on the training videos + those seconds and scored by FU9 unchanged.
No test-video labels are used. Writes results/fusion/fu9_soft_{enc}_selftrain.md.
Usage: uv run python scripts/fusion/e53_selftrain.py siglip2_so400m
"""
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ENC = sys.argv[1]
sys.argv = [sys.argv[0], ENC, "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
CONF = 0.9


def fit_predict(X, y, Xv):
    sc = StandardScaler().fit(X)
    clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(X), y)
    p = clf.predict_proba(sc.transform(Xv))
    return np.stack([p[:, list(clf.classes_).index(l)] if l in clf.classes_ else np.full(len(Xv), 1e-3)
                     for l in LABELS], 1)


def heads():
    P = {}
    F9.f3.P_START = F9.P_START_S
    for v in DEV:
        Xv = F9.data[v][1]
        tr = [u for u in DEV if u != v]
        Xtr = np.concatenate([F9.data[u][1] for u in tr])
        ytr = np.array([r["gold"] if r["gold"] in STEPS else "other" for u in tr for r in F9.data[u][0]])
        P0 = fit_predict(Xtr, ytr, Xv)
        S, post = F9.track(P0, F9.stay_fit(tr), 1.0, F9.LAG)
        labs = STEPS + ["bg"]
        marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in labs], 1)
        keep = marg.max(1) >= CONF
        yp = np.array([labs[j] if labs[j] in STEPS else "other" for j in marg.argmax(1)])[keep]
        truth = np.array([r["gold"] if r["gold"] in STEPS else "other" for r in F9.data[v][0]])[keep]
        P[v] = fit_predict(np.concatenate([Xtr, Xv[keep]]), np.concatenate([ytr, yp]), Xv)
        print(f"{v} pseudo-labels {keep.mean():.0%} of seconds, {np.mean(yp == truth):.0%} right "
              f"(steps {np.mean((yp == truth)[yp != 'other']):.0%})", flush=True)
    return P


F9.heads, F9.HEAD = heads, "selftrain"

if __name__ == "__main__":
    F9.main()
