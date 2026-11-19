"""E52: Erlang step durations in FU9's DAG tracker (k2/EXPERIMENTS.md E52). No API; CPU.

Wraps fu9_soft unchanged (lovo logistic head, DAG, β, lag): each step state becomes a chain of k sub-states with
stay q = 1 - k / mean, k = clip(round(mean² / var), 1, 4) from the training videos' gold durations; entry to
sub-state 1, the last one exits as FU9. Sub-states keep their (done, step) label, so FU9's marginals and
detectors work as they are. Writes results/fusion/fu9_soft_{enc}_erlang.md.
Usage: uv run python scripts/fusion/e52_erlang.py siglip2_so400m
"""
import collections
import sys

import numpy as np

ENC = sys.argv[1]
sys.argv = [sys.argv[0], ENC, "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402

f3, STEPS = F9.f3, F9.STEPS
K_MAX = 4
KS = {}
_build, _stay_fit = f3.build, F9.stay_fit


def stay_fit(train_vs):
    dur = collections.defaultdict(list)
    for u in train_vs:
        for a, b, c, _ in F9.gold[u]:
            if c in STEPS:
                dur[c].append(b - a)
    KS.clear()
    for s in STEPS:
        d = np.array(dur[s]) if len(dur[s]) > 1 else np.array([12.0])
        m = max(d.mean(), 1.5)
        k = int(np.clip(round(m ** 2 / d.var()) if d.var() > 0 else 1, 1, K_MAX))
        KS[s] = max(1, min(k, int(m)))  # q = 1 - k / m must stay ≥ 0
    return _stay_fit(train_vs)


def expand(S, T, stay, ks):
    """Chain each step state into ks[c] sub-states; the mean duration matches FU9's geometric stay."""
    E, first, last = [], {}, {}
    for i, (d, c) in enumerate(S):
        k = ks.get(c, 1) if c != "bg" else 1
        first[i] = len(E)
        E += [(d, c)] * k
        last[i] = len(E) - 1
    T2 = np.zeros((len(E), len(E)))
    for i, (d, c) in enumerate(S):
        k = last[i] - first[i] + 1
        out = T[i].copy()
        out[i] = 0.0
        if k == 1:
            T2[first[i], first[i]] = T[i, i]
        else:
            q = 1 - k * (1 - stay[c])  # mean 1/(1-stay) = k/(1-q)
            for j in range(first[i], last[i]):
                T2[j, j], T2[j, j + 1] = q, 1 - q
            T2[last[i], last[i]] = q
            out *= (1 - q) / (1 - T[i, i])
        for j, p in enumerate(out):
            if p:
                T2[last[i], first[j]] += p
    T2 /= T2.sum(1, keepdims=True)
    return E, T2


def build(mode, stay):
    S, T = _build(mode, stay)
    return expand(S, T, stay, KS)


S0, T0 = _build("dag", _stay_fit(F9.DEV))
S1, T1 = expand(S0, T0, _stay_fit(F9.DEV), {})
assert S1 == S0 and np.allclose(T1, T0), "k = 1 must reproduce FU9's matrix"

f3.build, F9.stay_fit = build, stay_fit
F9.HEAD = "erlang"  # not a named head: the lovo logistic head, output ..._erlang.md

if __name__ == "__main__":
    stay_fit(F9.DEV)
    print("k per step (all dev):", KS, flush=True)
    F9.main()
