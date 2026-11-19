"""E54: late fusion of three encoders' FU9 heads, and head agreement as a confidence (k2/EXPERIMENTS.md E54). No API; CPU.

save ENC: FU9's lovo logistic head on ENC -> data/e44_post/lovo_{ENC}/{v}.npz (t, P, classes).
ens: normalised geometric mean of the three on SigLIP 2's seconds (others matched within 0.6 s, as E45) ->
data/e44_post/e54_late3; then AUROC (K1-step call right vs wrong) of the DAG lag 32 s (β = 1) top marginal and of
head agreement -> results/fusion/e54_confidence.md. Score the fused head with fu9_soft.py ... post:data/e44_post/e54_late3.
Usage: uv run python scripts/fusion/e54_late.py save siglip2_so400m | ens
"""
import os
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

MODE = sys.argv[1]
ENCS = tuple(os.environ.get("E54_ENCS", "siglip2_so400m,dinov2_l14,qwen3vl_emb2b").split(","))  # E57: pairs
ENC = sys.argv[2] if MODE == "save" else ENCS[0]
sys.argv = [sys.argv[0], ENC, "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV


def save():
    P = F9.heads()
    d = Path(f"data/e44_post/lovo_{ENC}")
    d.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        np.savez(d / f"{v}.npz", t=np.array([r["t"] for r in F9.data[v][0]]), P=P[v], classes=np.array(LABELS))


def ens():
    out = Path(os.environ.get("E54_OUT", "data/e44_post/e54_late3"))
    out.mkdir(parents=True, exist_ok=True)
    F9.f3.P_START = F9.P_START_S
    conf = {"tracker top marginal": [], "head agreement": []}
    right = []
    for v in DEV:
        t = np.array([r["t"] for r in F9.data[v][0]])
        Ps = []
        for e in ENCS:
            z = np.load(f"data/e44_post/lovo_{e}/{v}.npz")
            k = np.abs(z["t"][None, :] - t[:, None]).argmin(1)
            assert np.abs(z["t"][k] - t).max() <= 0.6, (e, v)
            Ps.append(z["P"][k])
        G = np.exp(np.mean([np.log(np.clip(p, 1e-6, 1)) for p in Ps], 0))
        G /= G.sum(1, keepdims=True)
        np.savez(out / f"{v}.npz", t=t, P=G, classes=np.array(LABELS))
        S, post = F9.track(G, F9.stay_fit([u for u in DEV if u != v]), 1.0, F9.LAG)
        labs = STEPS + ["bg"]
        marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in labs], 1)
        heads = np.stack([p.argmax(1) for p in Ps], 1)
        for r in (x for x in F9.f3.rows if x["v"] == v):
            if r["kind"] == "error" or r["truth"] not in STEPS:
                continue
            k = max(int(np.searchsorted(t, r["t"], side="right")) - 1, 0)
            est = labs[marg[k].argmax()]
            right.append(est == r["truth"])
            conf["tracker top marginal"].append(marg[k].max())
            col = LABELS.index(est if est in STEPS else "other")
            conf["head agreement"].append((heads[k] == col).mean())
    y = np.array(right)
    L = ["# E54 — confidence of the late-fused tracker's K1-step calls (DAG lag 32 s, β = 1)", "",
         f"{len(y)} K1-step calls, {y.mean():.1%} right.", "",
         "| Confidence | AUROC (right vs wrong) | calls right at the top 50 % confidence | share of calls ≥ 0.9 / = 1 |",
         "|---|---|---|---|"]
    for n, c in conf.items():
        c = np.array(c)
        top = c >= np.median(c)
        hi = (c >= 0.9).mean() if n.startswith("tracker") else (c == 1).mean()
        L.append(f"| {n} | {roc_auc_score(y, c):.2f} | {y[top].mean():.1%} ({top.sum()}) | {hi:.0%} |")
    L += ["", "Rule (ii) (EXPERIMENTS.md E54, fixed before): head agreement is a usable silence signal if AUROC ≥ 0.70 "
          "and ≥ the top marginal's + 0.05."]
    if "E54_OUT" in os.environ:  # E57: fused posteriors only, E54's confidence file untouched
        return
    Path("results/fusion/e54_confidence.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    save() if MODE == "save" else ens()
