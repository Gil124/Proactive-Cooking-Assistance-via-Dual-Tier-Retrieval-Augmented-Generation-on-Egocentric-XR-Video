"""FU3: a step tracker over K2's matched labels (Notes/22 §3–4, k2/EXPERIMENTS.md FU3). No API.

Input: FU2's per-call labels (results/fusion/fu2_pred_<run>.jsonl, one arm). The tracker estimates,
at every VLM call, which K1 step the person is doing now (or `bg`: none of K1's), online.
Arms:
- argmax: the call's own label (`other` → bg), no memory;
- free HMM: same emissions and durations, any step may follow any step (smoothing only);
- chain: one fixed step order (K1's most common NEXT order), skipping allowed at a small cost;
- DAG: state = (completed steps, current step); a step may start once its K1 REQUIRES parents are
  done (projected onto action classes), else only at the omission cost δ;
- DAG lag: fixed-lag smoothing, the estimate for a call given 16 / 32 / 60 s later (FU3b);
- DAG offline: forward–backward on the DAG (needs the whole video; an upper bound, as Drop-DTW).
Emissions P(label | step) and mean step durations are estimated leave-one-video-out from dev
gold (K1 has numeric durations for 2 of 25 nodes only; Notes/22 §5 question 3).
Writes results/fusion/fu3_tracking.md. Usage: uv run python scripts/fusion/fu3_tracking.py [arm] [run]
"""
import collections
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ARM = sys.argv[1] if len(sys.argv) > 1 else "B"
RUN = sys.argv[2] if len(sys.argv) > 2 else "dev38_clean"
STEPS = ["crack", "mix_eggs", "season", "heat_fat", "eggs_into_pan", "cook", "plate"]
LABELS = STEPS + ["other"]
# K1 REQUIRES projected onto the dev classes (fat_into_pan merged into heat_fat, as FU2)
REQ = {"mix_eggs": {"crack"}, "eggs_into_pan": {"crack", "heat_fat"}, "cook": {"eggs_into_pan", "heat_fat"},
       "plate": {"cook"}}
CHAIN = ["crack", "mix_eggs", "season", "heat_fat", "eggs_into_pan", "cook", "plate"]
DT = 4.0          # seconds between calls (cap)
DELTA = 0.02      # omission / out-of-order start cost (relative)
P_START = 0.05    # per call, from bg, chance a K1 step starts
P_END_BG = 0.5    # when a step ends, chance the next call is bg rather than another step
ALPHA = 1.0       # Laplace smoothing of emissions

rows = [json.loads(x) for x in open(f"results/fusion/fu2_pred_{RUN}.jsonl")]
DEV = list(dict.fromkeys(r["v"] for r in rows))
for r in rows:
    r["truth"] = r["gold"] if r["gold"] in STEPS else "bg"


def fit(train):
    """Emissions P(label | state) and per-step stay probability, from training videos' gold."""
    em = {s: collections.Counter() for s in STEPS + ["bg"]}
    for r in train:
        em[r["truth"]][r[ARM] if r[ARM] in LABELS else "other"] += 1
    E = {s: np.array([(em[s][l] + ALPHA) / (sum(em[s].values()) + ALPHA * len(LABELS)) for l in LABELS])
         for s in em}
    dur = collections.defaultdict(list)
    for (v, gi), grp in itertools.groupby(train, key=lambda r: (r["v"], r["gi"])):
        grp = list(grp)
        if grp[0]["truth"] in STEPS:
            dur[grp[0]["truth"]].append(len(grp))
    stay = {s: 1 - 1 / max(np.mean(dur[s]) if dur[s] else 3.0, 1.5) for s in STEPS}
    return E, stay


def states_dag():
    """(done frozenset, current step or 'bg'); current is not in done."""
    out = []
    for k in range(len(STEPS) + 1):
        for d in itertools.combinations(STEPS, k):
            d = frozenset(d)
            out.append((d, "bg"))
            out += [(d, s) for s in STEPS if s not in d]
    return out


def allowed(done, s, mode):
    if mode == "free":
        return True
    if mode == "chain":
        nxt = [c for c in CHAIN if c not in done]
        return bool(nxt) and s == nxt[0]
    return REQ.get(s, set()) <= done


def build(mode, stay):
    S = states_dag() if mode != "free" else [(frozenset(), s) for s in STEPS] + [(frozenset(), "bg")]
    idx = {s: i for i, s in enumerate(S)}
    T = np.zeros((len(S), len(S)))
    for (d, c), i in idx.items():
        d2 = d if mode == "free" else (d | {c} if c != "bg" else d)
        cand = [s for s in STEPS if s not in d2] if mode != "free" else [s for s in STEPS if s != c]
        w = {s: (1.0 if allowed(d2, s, mode) else DELTA) for s in cand}
        z = sum(w.values()) or 1.0
        if c == "bg":
            T[i, i] += 1 - P_START if cand else 1.0
            for s, ws in w.items():
                T[i, idx[(d2, s)]] += P_START * ws / z
        else:
            T[i, i] += stay[c]
            go = 1 - stay[c]
            T[i, idx[(d2, "bg")]] += go * (P_END_BG if cand else 1.0)
            for s, ws in w.items():
                T[i, idx[(d2, s)]] += go * (1 - P_END_BG) * ws / z
    T /= T.sum(1, keepdims=True)
    return S, T


def track(seq, mode, E, stay, offline=False, lag=0, return_post=False):
    S, T = build(mode, stay)
    cur = [c for _, c in S]
    B = np.array([[E[c][LABELS.index(r[ARM] if r[ARM] in LABELS else "other")] for c in cur] for r in seq])
    pi = np.array([1.0 if (not d and c == "bg") else 0.0 for d, c in S])
    pi /= pi.sum()
    al = np.zeros((len(seq), len(S)))
    a = pi * B[0]
    al[0] = a / a.sum()
    for t in range(1, len(seq)):
        a = (al[t - 1] @ T) * B[t]
        al[t] = a / a.sum()
    post = al
    if lag:  # fixed-lag smoothing (FU3b): the estimate for call t is given at call t + lag
        post = al.copy()
        for t in range(len(seq)):
            be = np.ones(len(S))
            for u in range(min(t + lag, len(seq) - 1), t, -1):
                be = T @ (B[u] * be)
                be /= be.sum()
            post[t] = al[t] * be / (al[t] * be).sum()
    if offline:
        be = np.ones(len(S))
        post = al.copy()
        for t in range(len(seq) - 2, -1, -1):
            be = T @ (B[t + 1] * be)
            be /= be.sum()
            post[t] = al[t] * be
            post[t] /= post[t].sum()
    if return_post:  # FU4 reads the full state posterior
        return S, post
    labs = STEPS + ["bg"]
    marg = np.stack([post[:, [i for i, c in enumerate(cur) if c == l]].sum(1) for l in labs], 1)
    return [labs[j] for j in marg.argmax(1)]


def main():
    LAGS = (4, 8, 15)  # calls: ~15, 30, 60 s at one call per 4 s
    est = {k: {} for k in ("argmax", "free HMM", "chain", "DAG") + tuple(f"DAG lag {l * 4} s" for l in LAGS)
           + ("DAG offline",)}
    for v in DEV:
        train = [r for r in rows if r["v"] != v]
        seq = [r for r in rows if r["v"] == v]
        E, stay = fit(train)
        est["argmax"][v] = [r[ARM] if r[ARM] in STEPS else "bg" for r in seq]
        est["free HMM"][v] = track(seq, "free", E, stay)
        est["chain"][v] = track(seq, "chain", E, stay)
        est["DAG"][v] = track(seq, "dag", E, stay)
        for l in LAGS:
            est[f"DAG lag {l * 4} s"][v] = track(seq, "dag", E, stay, lag=l)
        est["DAG offline"][v] = track(seq, "dag", E, stay, offline=True)


    def metrics(name):
        ok = n = fp = nb = sw = 0
        hit = tot = 0
        mins = 0.0
        for v in DEV:
            seq = [r for r in rows if r["v"] == v]
            e = est[name][v]
            mins += (seq[-1]["t"] - seq[0]["t"]) / 60
            sw += sum(a != b for a, b in zip(e, e[1:]) if "bg" not in (a, b))
            steps = collections.defaultdict(list)
            for r, x in zip(seq, e):
                if r["kind"] == "error":
                    continue
                if r["truth"] in STEPS:
                    n += 1
                    ok += x == r["truth"]
                    steps[r["gi"]].append(x)
                else:
                    nb += 1
                    fp += x != "bg"
            for gi, xs in steps.items():
                tot += 1
                hit += collections.Counter(xs).most_common(1)[0][0] == seq[[r["gi"] for r in seq].index(gi)]["truth"]
        return ok / n, fp / nb, hit, tot, sw / mins * 10


    L = [f"# FU3 — step tracking over matched K2 labels ({RUN}, FU2 arm {ARM})", "",
         "Online estimate of the current K1 step at every VLM call; emissions and durations "
         "leave-one-video-out from dev gold; calls on error-annotated steps excluded from the scores.", "",
         "| Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) | step-to-step switches / 10 min |",
         "|---|---|---|---|---|"]
    for k in est:
        acc, fpr, h, t, sw = metrics(k)
        L.append(f"| {k} | {acc:.0%} | {fpr:.0%} | {h} / {t} ({h / t:.0%}) | {sw:.1f} |")
    out = Path("results/fusion")
    (out / f"fu3_tracking_{ARM}{'' if RUN == 'dev38_clean' else '_' + RUN}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
