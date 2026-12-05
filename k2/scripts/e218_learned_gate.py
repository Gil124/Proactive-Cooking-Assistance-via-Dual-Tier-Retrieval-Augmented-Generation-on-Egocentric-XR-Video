"""E218: a learned gate in place of the hand-made skip rule (k2/EXPERIMENTS.md E218). CPU; re-scores E204.

E200 / E214's skip rule decides from one hand-picked signal (the 32 × 32 thumbnail's change since the last look).
Research systems put a small learned model in front of the big one (StreamBridge's activation model, Dispider,
StreamMind). Here a logistic regression on the cheap per-frame signals K2 already computes (thumbnail change since the
last kept look, mean and peak optical flow, lowest SSIM, mean residual, mean hand score, embedding distance, seconds
since the last kept look) predicts whether the 4B's verb at this look differs from its verb at the previous look.
The labels are the observer's own answers (E204's run), never HD-EPIC's annotations. Trained on one participant's
videos and used on the other's (P03 → P04 and P04 → P03), with E200's budget mechanism unchanged (running median over
the last 300 ticks, first 20 kept, a look at least every 4 s). Against the hand rule and evenly dropping, F1 above
chance on the 39 dev videos. Writes results/understanding/e218_learned_gate.md.
"""
import bisect
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e194_moments import local_change  # noqa: E402
from e196_min_event import entries  # noqa: E402
from e198_skip_static import evenly  # noqa: E402
from e200_skip_gap import SAVE, kept  # noqa: E402

G = 4.0
NAMES = ("thumb change", "flow mean", "flow peak", "lowest ssim", "residual", "hand", "embedding distance", "seconds since")


def verb(r):
    return (r["text"].get("action") or "").strip().lower().split(",")[0].split(" ")[0].strip(" .:")


def feats(z, i, ref, gap):
    s = slice(ref + 1, i + 1) if i > ref else slice(i, i + 1)
    e0, e1 = z["emb"][ref], z["emb"][i]
    cos = float(e0 @ e1 / (np.linalg.norm(e0) * np.linalg.norm(e1) + 1e-9))
    return [local_change(z["thumb"][i], z["thumb"][ref]), z["flow"][s].mean(), z["flow"][s].max(), z["ssim"][s].min(),
            z["residual"][s].mean(), z["hand"][s].mean(), 1 - cos, gap]


def load(v):
    R = [json.loads(x) for x in open(OUT / "e204_defs" / f"{v}.jsonl")]
    z = dict(np.load(OUT / "signals" / f"{v}.npz")) | dict(np.load(OUT / "signals_hand" / f"{v}.npz"))
    ts = np.array([r["t"] for r in R])
    idx = np.abs(z["t"][None, :] - ts[:, None]).argmin(1)
    return R, z, ts, idx


def train(V):
    """Every grid look against the previous one: did the 4B's verb change?"""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    X, y = [], []
    for v in V:
        R, z, ts, idx = load(v)
        for k in range(1, len(R)):
            X.append(feats(z, idx[k], idx[k - 1], ts[k] - ts[k - 1]))
            y.append(verb(R[k]) != verb(R[k - 1]))
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(np.nan_to_num(X), y)


def gate(v, model):
    """E200's mechanism with the model's probability in place of the thumbnail change."""
    R, z, ts, idx = load(v)
    win, order, keep, ref = deque(), [], [], idx[0]
    for k, i in enumerate(idx):
        p = float(model.predict_proba(np.nan_to_num([feats(z, i, ref, ts[k] - (keep[-1] if keep else ts[0]))]))[0, 1])
        thr = order[min(len(order) - 1, int(SAVE * (len(order) - 1)))] if len(order) >= 20 else -np.inf
        if k < 20 or p > thr or ts[k] - keep[-1] >= G:
            keep.append(ts[k])
            ref = i
        win.append(p)
        bisect.insort(order, p)
        if len(win) > 300:
            del order[bisect.bisect_left(order, win.popleft())]
    return keep


def main():
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    who = {v: v.split("-")[0] for v in V}
    R = {v: [json.loads(x) for x in open(OUT / "e204_defs" / f"{v}.jsonl")] for v in V}
    arms, coef = {}, {}
    for p in sorted(set(who.values())):
        m = train([v for v in V if who[v] != p])
        coef[p] = m[-1].coef_[0]
        for v in V:
            if who[v] == p:
                z = dict(np.load(OUT / "signals" / f"{v}.npz")) | {"thumb": np.load(OUT / "signals_hand" / f"{v}.npz")["thumb"]}
                hand = kept(R[v], z, G)
                arms.setdefault("learned gate (other participant's model)", {})[v] = gate(v, m)
                arms.setdefault("hand rule (E200 / E214)", {})[v] = hand
                arms.setdefault("evenly, as many as the learned gate", {})[v] = evenly(R[v], len(arms["learned gate (other participant's model)"][v]))
                arms.setdefault("all looks (every 2 s)", {})[v] = [r["t"] for r in R[v]]
    ms = np.median([r["ms"] for v in V for r in R[v]]) / 1000
    rng = np.random.default_rng(0)
    L = ["# E218: a learned gate in place of the hand-made skip rule (E204's looks, 39 dev videos; objective)", "",
         "Trained on the observer's own verb changes (not on HD-EPIC's labels), on the other participant's videos.", "",
         "| Arm | looks kept | GPU share | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|---|"]
    ex, frac = {}, {}
    for name, keep in arms.items():
        E = {v: entries(R[v], set(keep[v]), 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        n = frac[name] = sum(len(keep[v]) for v in V) / sum(len(R[v]) for v in V)
        share = sum(len(keep[v]) * ms for v in V) / sum(R[v][-1]["t"] + 2 for v in V)
        L.append(f"| {name} | {n:.0%} | {share:.0%} | {f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    a = "learned gate (other participant's model)"
    L += ["", "Per-video differences of F1 above chance:"]
    lo = None
    for b in ("hand rule (E200 / E214)", "evenly, as many as the learned gate", "all looks (every 2 s)"):
        for tau in (1, 3):
            d = [ex[(a, tau)][v] - ex[(b, tau)][v] for v in V]
            lw, h = boot(d)
            if b.startswith("hand") and tau == 3:
                lo = lw
            L.append(f"- learned − {b}, τ {tau} s: {np.mean(d):+.3f} ({lw:+.3f} … {h:+.3f})")
    L += ["", "Weights (standardised features), per held-out participant:"]
    for p, c in coef.items():
        L.append(f"- model used on {p}: " + ", ".join(f"{n} {w:+.2f}" for n, w in zip(NAMES, c)))
    L += ["", "Rule (EXPERIMENTS.md E218, fixed before): the learned gate replaces the hand rule if learned − hand rule at 3 s "
          f"has an interval above 0 ({lo:+.3f}) and it keeps no more looks than the hand rule + 5 points "
          f"({frac[a]:.0%} vs {frac['hand rule (E200 / E214)']:.0%}): "
          + ("met" if lo > 0 and frac[a] <= frac["hand rule (E200 / E214)"] + 0.05 else "not met") + "."]
    Path("results/understanding/e218_learned_gate.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
