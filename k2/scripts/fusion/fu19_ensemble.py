"""FU19: FU16's omission-alert look as a prompt ensemble, P(yes) averaged over the three wordings (k2/EXPERIMENTS.md FU19).
CPU only: re-scores FU16's stored first-token P(yes) (data/runs/fu16_alert_pyes{,_p2,_p3}.json).

Each window's P(yes) = the mean over wordings; then FU16's keep score (1 − min over named parents of max over windows)
and held-out-by-video threshold. Arm B (reported): each wording's logit shifted by its mean logit over the other videos'
windows (Batch Calibration, held out), then the mean logit. Robustness: the three pairs of wordings.
Writes results/fusion/fu19_ensemble.md. Usage: uv run python scripts/fusion/fu19_ensemble.py
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import auroc, threshold  # noqa: E402
from fu13_alert_look import DEV, fine_logs  # noqa: E402
from fu16_review import alerts  # noqa: E402

RUNS = Path("data/runs")
W = {"1": "", "2": "_p2", "3": "_p3"}


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def score(al, mins, win):
    """win[qid][parent] = list of per-window P(yes) → FU16's measures with a held-out threshold."""
    ks = {a["qid"]: 1 - min(max(win[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    th = {v: threshold([a for a in al if a["video"] != v], ks) for v in {a["video"] for a in al}}
    kept = [a for a in al if ks[a["qid"]] >= th[a["video"]]]
    tr = sum(a["true"] for a in kept)
    return {"n": len(kept), "true": tr, "fa10": (len(kept) - tr) / mins * 10, "prec": tr / max(len(kept), 1), "auroc": auroc(al, ks)}


def mean_win(G, ws, al, calib=False):
    out = {}
    for a in al:
        q, v = a["qid"], a["video"]
        out[q] = {}
        for p in a["missing"]:
            if calib:
                L = []
                for w in ws:
                    other = [x for k, d in G[w].items() if not k.startswith(v + "@") for xs in d.values() for x in xs]
                    L.append(logit(G[w][q][p]) - logit(other).mean())
                out[q][p] = list(1 / (1 + np.exp(-np.mean(L, 0)))) if L[0].size else []
            else:
                out[q][p] = list(np.mean([G[w][q][p] for w in ws], 0)) if G[ws[0]][q][p] else []
    return out


def main():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    raw_true = sum(a["true"] for a in al)
    raw_fa = (len(al) - raw_true) / mins * 10

    def ok(r):
        return r["fa10"] <= 0.5 * raw_fa and r["true"] >= 0.8 * raw_true

    R = {f"wording {w} alone (FU16{'' if w == '1' else 'b' if w == '2' else 'c'})": score(al, mins, G[w]) for w in W}
    R["mean of the three wordings (FU19)"] = score(al, mins, mean_win(G, list(W), al))
    R["B: Batch-Calibrated mean logit (reported)"] = score(al, mins, mean_win(G, list(W), al, calib=True))
    pairs = {f"pair {a}+{b}": score(al, mins, mean_win(G, [a, b], al)) for a, b in combinations(W, 2)}
    R.update(pairs)
    L = ["# FU19: the omission-alert look as a prompt ensemble (FU16's stored P(yes); CaptainCook4D dev; objective truth)", "",
         f"{len(al)} alerts ({raw_true} true), {mins:.0f} min of video; raw detector {raw_fa:.2f} false / 10 min. "
         "Threshold held out by video (FU16).", "",
         "| Arm | kept | true kept (of %d) | false / 10 min | precision | AUROC | FU13's rule |" % raw_true, "|---|---|---|---|---|---|---|"]
    L += [f"| {k} | {r['n']} | {r['true']} ({r['true'] / raw_true:.0%}) | {r['fa10']:.2f} | {r['prec']:.0%} | {r['auroc']:.3f} | "
          f"{'met' if ok(r) else 'not met'} |" for k, r in R.items()]
    met = ok(R["mean of the three wordings (FU19)"]) and sum(ok(r) for r in pairs.values()) >= 2
    L += ["", f"Rule (EXPERIMENTS.md FU19, fixed before): the three-wording mean meets FU13's rule and ≥ 2 of 3 pairs do: "
          f"{'met' if met else 'not met'}."]
    Path("results/fusion/fu19_ensemble.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
