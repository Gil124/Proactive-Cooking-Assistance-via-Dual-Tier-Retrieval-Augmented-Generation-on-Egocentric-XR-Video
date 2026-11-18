"""FU9: soft per-second evidence from the light model into the REQUIRES-DAG tracker (k2/EXPERIMENTS.md FU9).

No VLM, no API. A logistic head on 1 fps encoder features (data/emb1/{enc}/{v}.npz, E15e) gives
p(class | frame) for the 7 dev K1 classes + `other`, leave one video out. With class_weight=balanced
the head's posterior is proportional to the likelihood under a uniform prior, i.e. already the
hybrid-HMM scaled likelihood p(x | c) / p(x); emissions are that to the power β. Tracker = FU3's
DAG at 1 s steps; detectors and synthetic edits as FU4 / FU6, re-timed in seconds.
Usage: uv run python scripts/fusion/fu9_soft.py [encoder] [head]   (head: lovo | oracle | joint | e39 | post:<dir> | ens:<dir>)
joint (FU9c): the lovo head times K2's own evidence — at each VLM call's second, FU3's leave-one-out
emission P(K2 label | step) for arm B (the Mac matcher); both channels in one tracker.
Writes results/fusion/fu9_soft_{encoder}.md.
"""
import collections
import csv
import os
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ENC = sys.argv[1] if len(sys.argv) > 1 else "eupe_vitb16"
HEAD = sys.argv[2] if len(sys.argv) > 2 else "lovo"
sys.argv = sys.argv[:1] + ["D"]  # fu3 reads its arm from argv: D = the FU3b comparison rows
sys.path.insert(0, "scripts/fusion")
import fu3_tracking as f3  # noqa: E402

STEPS, REQ, LABELS = f3.STEPS, f3.REQ, f3.LABELS
DEV = f3.DEV
CLEAN = [v for v in DEV if v != "22_41"]  # FU5a
D = Path("data/datasets/captaincook4d")
MERGE = {"fat_into_pan": "heat_fat"}
BETAS = (0.25, 1.0)
THETA, COOL, LAG = 0.5, 60, 32
P_START_S = 1 - 0.95 ** 0.25
# FU9b (EXPERIMENTS.md E39 rule 3): K1 class -> E39 verb family; "other" = max(none, other)
FAM = {"crack": "crack", "mix_eggs": "mix", "season": "add", "eggs_into_pan": "add", "heat_fat": "heat",
       "cook": "heat", "plate": "take"}

gold = collections.defaultdict(list)
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), MERGE.get(r["label"], r["label"]),
                                    r["source_label"]))
err = collections.defaultdict(list)
for r in csv.DictReader(open(D / "errors.csv")):
    if r["video_id"] in DEV and r["t_start"] != "-1.000":
        err[r["video_id"]].append((float(r["t_start"]), float(r["t_end"])))
err_steps = {(r["video_id"], r["step"]) for r in csv.DictReader(open(D / "errors.csv"))}


def seconds(v):
    """Per-second stream for video v: dicts with t, gi, kind, gold, truth; plus the feature matrix."""
    z = np.load(f"data/emb1/{ENC}/{v}.npz")
    t, e = z["t"], z["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    seq = []
    for ti in t:
        g = [(i, s) for i, s in enumerate(gold[v]) if s[0] <= ti < s[1]]
        if not g:
            kind, gi, cls = "between", None, "other"
        else:
            gi, s = g[0]
            cls = s[2]
            bad = (v, s[3]) in err_steps or any(a <= ti <= b for a, b in err[v])
            kind = "error" if bad else ("other" if cls == "other" else "k1")
        seq.append({"v": v, "t": float(ti), "gi": gi, "kind": kind, "gold": cls,
                    "truth": cls if cls in STEPS else "bg"})
    return seq, e


data = {v: seconds(v) for v in DEV}


def heads():
    """Per-video P[t, LABELS] from a head trained on the other dev videos (or one-hot gold)."""
    P = {}
    for v in DEV:
        seq, X = data[v]
        if HEAD == "e39":  # FU9b: E39's cross-recipe family head, mapped to K1 classes (pre-registered)
            z = np.load(f"data/e39_family_post/{ENC}/{v}.npz")
            cls = list(z["classes"])
            ts = np.array([r["t"] for r in seq])
            k = np.clip(np.searchsorted(z["t"], ts, side="right") - 1, 0, len(z["t"]) - 1)
            Q = z["P"][k]
            col = lambda f: Q[:, cls.index(f)] if f in cls else np.full(len(ts), 1e-3)
            P[v] = np.stack([col(FAM[l]) if l in FAM else np.maximum(col("none"), col("other")) for l in LABELS], 1)
            continue
        if HEAD.startswith("post:"):  # E44: saved per-second posteriors over LABELS (data/e44_post/...)
            z = np.load(f"{HEAD[5:]}/{v}.npz")
            assert list(z["classes"]) == LABELS
            P[v] = z["P"]
            continue
        if HEAD == "oracle":
            P[v] = np.array([[1.0 if (r["gold"] if r["gold"] in STEPS else "other") == l else 0.0 for l in LABELS]
                             for r in seq]) * 0.98 + 0.02 / len(LABELS)
            continue
        Xtr = np.concatenate([data[u][1] for u in DEV if u != v])
        ytr = np.array([r["gold"] if r["gold"] in STEPS else "other" for u in DEV if u != v for r in data[u][0]])
        sc = StandardScaler().fit(Xtr)
        clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(Xtr), ytr)
        p = clf.predict_proba(sc.transform(X))
        P[v] = np.stack([p[:, list(clf.classes_).index(l)] if l in clf.classes_ else np.full(len(X), 1e-3)
                         for l in LABELS], 1)
        if HEAD.startswith("ens:"):  # E44d: normalised geometric mean with saved posteriors (retrieval arm)
            z = np.load(f"{HEAD[4:]}/{v}.npz")
            assert list(z["classes"]) == LABELS
            G = np.sqrt(np.clip(P[v], 1e-6, 1) * np.clip(z["P"], 1e-6, 1))
            P[v] = G / G.sum(1, keepdims=True)
        if HEAD == "joint":  # FU9c: K2's label as a second channel, carried as extra columns
            f3.ARM = "B"
            E, _ = f3.fit([r for r in f3.rows if r["v"] != v])
            K = np.ones_like(P[v])
            ts = np.array([r["t"] for r in seq])
            for r in (x for x in f3.rows if x["v"] == v):
                k = max(int(np.searchsorted(ts, r["t"], side="right")) - 1, 0)
                lab = LABELS.index(r["B"] if r["B"] in LABELS else "other")
                e = np.array([E[l if l in STEPS else "bg"][lab] for l in LABELS])
                K[k] = e / e.mean()
            P[v] = np.concatenate([P[v], K], 1)
        print(v, "head done", flush=True)
    return P


def stay_fit(train_vs):
    dur = collections.defaultdict(list)
    for u in train_vs:
        for a, b, c, _ in gold[u]:
            if c in STEPS:
                dur[c].append(b - a)
    return {s: 1 - 1 / max(np.mean(dur[s]) if dur[s] else 12.0, 1.5) for s in STEPS}


def track(P, stay, beta, lag=0, model=None):
    """Posterior over DAG states per second (online, or fixed-lag)."""
    S, T = model or f3.build("dag", stay)
    cur = [c for _, c in S]
    col = [LABELS.index(c if c != "bg" else "other") for c in cur]
    K = P[:, len(LABELS):] if P.shape[1] > len(LABELS) else None
    B = (P[:, col] + 1e-6) ** beta
    if K is not None:
        B = B * K[:, col]
    pi = np.array([1.0 if (not d and c == "bg") else 0.0 for d, c in S])
    al = np.zeros((len(P), len(S)))
    a = pi * B[0]
    al[0] = a / a.sum()
    for t in range(1, len(P)):
        a = (al[t - 1] @ T) * B[t]
        al[t] = a / a.sum()
    if not lag:
        return S, al
    post = al.copy()
    for t in range(len(P)):
        be = np.ones(len(S))
        for u in range(min(t + lag, len(P) - 1), t, -1):
            be = T @ (B[u] * be)
            be /= be.sum()
        post[t] = al[t] * be / (al[t] * be).sum()
    return S, post


# ---- synthetic edits on the per-second stream (FU4's, re-timed in seconds) ----
def blocks(seq):
    out, i = [], 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1]["gi"] == seq[i]["gi"]:
            j += 1
        if seq[i]["truth"] in STEPS:
            out.append((seq[i]["truth"], i, j))
        i = j + 1
    return out


def edits(seq):
    """Yield (name, index order, event index in the new order)."""
    bl = blocks(seq)
    present = [c for c, _, _ in bl]
    for x in ("crack", "heat_fat", "eggs_into_pan", "cook"):
        if x not in present:
            continue
        first_x = min(i for c, i, _ in bl if c == x)
        kids = [(c, i) for c, i, _ in bl if x in REQ.get(c, set()) and i > first_x]
        if not kids:
            continue
        drop = {k for c, i, j in bl if c == x for k in range(i, j + 1)}
        keep = [k for k in range(len(seq)) if k not in drop]
        yield f"delete {x}", keep, keep.index(min(i for _, i in kids))
    for p, c in (("crack", "mix_eggs"), ("eggs_into_pan", "cook")):
        bp = [b for b in bl if b[0] == p]
        bc = [b for b in bl if b[0] == c]
        if not bp or not bc or bc[0][1] < bp[0][1]:
            continue
        _, pi, _ = bp[0]
        _, ci, cj = bc[0]
        order = list(range(pi)) + list(range(ci, cj + 1)) + [k for k in range(pi, len(seq)) if not ci <= k <= cj]
        yield f"swap {c} before {p}", order, pi


def fires(flags):
    out, last = [], -10 ** 9
    for i, f in enumerate(flags):
        if f and i - last >= COOL:
            out.append(i)
            last = i
    return out


def det_raw(P, once):
    lab = [LABELS[j] for j in P[:, :len(LABELS)].argmax(1)]
    cnt, seen, flag = collections.Counter(), set(), []
    for s in lab:
        flag.append(s in STEPS and bool(REQ.get(s, set()) - seen))
        if s in STEPS:
            cnt[s] += 1
            if cnt[s] >= 8:  # a parent counts as seen after 8 s labelled (FU6b's two calls at 4 s)
                seen.add(s)
    flag = [sum(flag[max(0, i - 15):i + 1]) >= 12 for i in range(len(flag))]
    if not once:
        return fires(flag)
    out, told = [], set()
    for i, f in enumerate(flag):
        if f and lab[i] not in told:
            out.append(i)
            told.add(lab[i])
    return out


_memo = {}


def det_dur(P, stay, beta, model, rho, theta=0.5):
    """FU11: at a step's onset (online DAG marginal ≥ θ), alert if a parent's evidence seconds so far
    (Σ head posterior, not the tracker's) are below ρ × the parent's mean training duration."""
    key = (hash(P.tobytes()), beta, 0)
    if key not in _memo:
        _memo.clear() if len(_memo) > 8 else None
        _memo[key] = track(P, stay, beta, 0, model)
    S, al = _memo[key]
    out = []
    for c in STEPS:
        par = REQ.get(c, set()) & set(STEPS)
        if not par:
            continue
        m = al[:, [i for i, (_, x) in enumerate(S) if x == c]].sum(1)
        on = np.nonzero(m >= theta)[0]
        if not len(on):
            continue
        k = int(on[0])
        ev = {p: P[:k + 1, LABELS.index(p)].sum() for p in par}
        if any(ev[p] < rho / (1 - stay[p]) for p in par):  # mean duration d̄ = 1 / (1 − stay)
            out.append(k)
    return sorted(out)


def det_dag(P, stay, beta, lag, once, model):
    key = (hash(P.tobytes()), beta, lag)  # once / not once share one posterior
    if key not in _memo:
        _memo.clear() if len(_memo) > 8 else None
        _memo[key] = track(P, stay, beta, lag, model)
    S, post = _memo[key]
    bad = np.array([c in STEPS and bool(REQ.get(c, set()) - d) for d, c in S])
    if not once:
        return [i + lag for i in fires(post[:, bad].sum(1) >= THETA)]
    out = []
    for st in STEPS:
        cols = np.array([b and c == st for b, (d, c) in zip(bad, S)])
        if cols.any():
            hit = np.nonzero(post[:, cols].sum(1) >= THETA)[0]
            if len(hit):
                out.append(int(hit[0]) + lag)
    return sorted(out)


def main():
    t0 = time.time()
    P = heads()
    t_head = time.time() - t0
    L = [f"# FU9 — soft per-second evidence ({ENC}, head {HEAD})", ""]
    # head quality per second, inside non-error K1 steps
    ok = n = 0
    for v in DEV:
        for r, p in zip(data[v][0], P[v]):
            if r["kind"] == "k1":
                n += 1
                ok += LABELS[p[:len(LABELS)].argmax()] == r["truth"]
    L += [f"Head argmax right on {ok / n:.0%} of {n} K1-step seconds (leave one video out).", ""]

    # ---- tracking, scored at FU2's call times (FU3's measures) ----
    L += ["## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)", "",
          "| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |", "|---|---|---|---|---|"]
    for beta in BETAS:
        for name, lag in (("argmax", None), ("DAG online", 0), ("DAG lag 32 s", LAG)):
            if name == "argmax" and beta != BETAS[0]:
                continue
            okc = nc = fp = nb = hit = tot = 0
            for v in DEV:
                seq = data[v][0]
                ts = np.array([r["t"] for r in seq])
                if lag is None:
                    est = [LABELS[j] if LABELS[j] in STEPS else "bg" for j in P[v][:, :len(LABELS)].argmax(1)]
                else:
                    stay = stay_fit([u for u in DEV if u != v])
                    f3.P_START = P_START_S
                    S, post = track(P[v], stay, beta, lag)
                    labs = STEPS + ["bg"]
                    marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in labs], 1)
                    est = [labs[j] for j in marg.argmax(1)]
                steps = collections.defaultdict(list)
                for r in (x for x in f3.rows if x["v"] == v):
                    if r["kind"] == "error":
                        continue
                    k = max(int(np.searchsorted(ts, r["t"], side="right")) - 1, 0)
                    x = est[k]
                    if r["truth"] in STEPS:
                        nc += 1
                        okc += x == r["truth"]
                        steps[r["gi"]].append((x, r["truth"]))
                    else:
                        nb += 1
                        fp += x != "bg"
                for xs in steps.values():
                    tot += 1
                    hit += collections.Counter(a for a, _ in xs).most_common(1)[0][0] == xs[0][1]
            L.append(f"| {beta} | {name} | {okc / nc:.1%} ({okc} / {nc}) | {fp / nb:.1%} ({fp} / {nb}) | {hit} / {tot} ({hit / tot:.0%}) |")

    # ---- detection on synthetic deviations ----
    L += ["", "## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)", "",
          "Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.", "",
          "| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |",
          "|---|---|---|---|---|---|---|---|"]
    f3.P_START = P_START_S
    t_track = []
    for beta in BETAS:
        dets = {}
        for once in (False, True):
            sfx = ", once per step" if once else ""
            if beta == BETAS[0]:
                dets["argmax 12-of-16 s" + sfx] = (lambda Pv, st, m, o=once: det_raw(Pv, o))
            dets["DAG online" + sfx] = (lambda Pv, st, m, o=once, b=beta: det_dag(Pv, st, b, 0, o, m))
            dets["DAG lag 32 s" + sfx] = (lambda Pv, st, m, o=once, b=beta: det_dag(Pv, st, b, LAG, o, m))
        if os.environ.get("FU11") and beta == 1.0:
            for rho in (0.15, 0.3, 0.5):
                dets[f"FU11 dur ρ = {rho}"] = (lambda Pv, st, m, r=rho: det_dur(Pv, st, 1.0, m, r))
        res = {d: {"fa": 0, "min": 0.0, "h30": 0, "h60": 0, "ev": 0, "in": 0, "all": 0, "delay": []} for d in dets}
        for v in CLEAN:
            stay = stay_fit([u for u in DEV if u != v])
            model = f3.build("dag", stay)
            seq, Pv = data[v][0], P[v]
            for d, fn in dets.items():
                t1 = time.time()
                res[d]["fa"] += len(fn(Pv, stay, model))
                t_track.append((time.time() - t1) / len(Pv))
                res[d]["min"] += len(Pv) / 60
            for name, order, ev in edits(seq):
                Pe = Pv[order]
                for d, fn in dets.items():
                    al = fn(Pe, stay, model)
                    rr = res[d]
                    rr["ev"] += 1
                    rr["all"] += len(al)
                    win = [a for a in al if ev - 10 <= a <= ev + 60]
                    rr["in"] += len(win)
                    rr["h60"] += bool(win)
                    rr["h30"] += any(a <= ev + 30 for a in win)
                    if win:
                        rr["delay"].append(min(win) - ev)
            print(v, "detection done", round(time.time() - t0), "s", flush=True)
        for d, rr in res.items():
            fa = rr["fa"] / rr["min"] * 10
            rec, prec = rr["h60"] / rr["ev"], (rr["in"] / rr["all"] if rr["all"] else 0)
            ok = rec >= 0.5 and fa <= 1 and prec >= 0.7
            md = f"{np.median(rr['delay']):.0f} s" if rr["delay"] else "–"
            L.append(f"| {beta} | {d} | {fa:.2f} | {rr['h30'] / rr['ev']:.0%} | {rec:.0%} | {md} | "
                     f"{prec:.0%} ({rr['in']} / {rr['all']}) | {'met' if ok else '–'} |")
        L.append("")
    L += [f"Cost: head training (all folds) {t_head:.0f} s; detector per second of video "
          f"median {np.median(t_track) * 1000:.1f} ms (Mac CPU, includes the 32 s lag)."]
    tag = ('_ens_' if HEAD.startswith('ens:') else '_') + Path(HEAD).stem
    out = Path("results/fusion") / f"fu9_soft_{ENC}{'' if HEAD == 'lovo' else tag}{'_fu11' if os.environ.get('FU11') else ''}.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
