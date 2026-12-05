"""FU24 check (after the rule, disclosed; k2/EXPERIMENTS.md FU24): is the black-frame calibration's gain more than any
per-question offset of the same size would give? Control: each wording's P_blind values shuffled across the parent
steps (500 shuffles); the share of shuffles that pass FU24's own test is the chance of passing by luck. Also reports
FU21's moments (all kept alerts, and true alerts only) for FU16, FU24 and the three-wording mean with and without
calibration. Writes results/fusion/fu24_check.md. Usage: uv run python scripts/fusion/fu24_check.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import threshold  # noqa: E402
from fu13_alert_look import DEV, fine_logs, parents  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, logit, mean_win, score  # noqa: E402
from fu21_moments import caught, moments  # noqa: E402


def calib(G, B):
    return {q: {p: list(1 / (1 + np.exp(-(logit(xs) - logit(B[p]))))) if xs else [] for p, xs in d.items()} for q, d in G.items()}


def kept_of(al, win):
    ks = {a["qid"]: 1 - min(max(win[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    th = {v: threshold([a for a in al if a["video"] != v], ks) for v in {a["video"] for a in al}}
    return [a for a in al if ks[a["qid"]] >= th[a["video"]]]


def main():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    B = {w: json.loads((RUNS / f"fu24_blind{s}.json").read_text()) for w, s in W.items()}
    P = parents()
    M = {v: moments(v, P[v.split("_")[0]]) for v in DEV}
    n_m = sum(len(m) for m in M.values())

    rng = np.random.default_rng(0)
    base = {w: score(al, mins, G[w]) for w in W}
    real = {w: score(al, mins, calib(G[w], B[w])) for w in W}

    def better(r0, r1):
        return r1["true"] > r0["true"] and r1["fa10"] <= r0["fa10"] + 1e-9

    n, per, both = 500, {w: 0 for w in W}, 0
    for _ in range(n):
        wins = 0
        for w in W:
            keys = list(B[w])
            S = dict(zip(keys, rng.permutation([B[w][k] for k in keys])))
            ok = better(base[w], score(al, mins, calib(G[w], S)))
            per[w] += ok
            wins += ok
        both += wins >= 2
    L = ["# FU24 check: calibration by black frames vs the same offsets shuffled across questions (after the rule; objective)", "",
         "| Wording | FU16 true kept, false / 10 min | FU24 | shuffles that also pass (of %d) |" % n, "|---|---|---|---|"]
    for w in W:
        L.append(f"| {w} | {base[w]['true']}, {base[w]['fa10']:.2f} | {real[w]['true']}, {real[w]['fa10']:.2f} | {per[w]} ({per[w] / n:.0%}) |")
    L += ["", f"Shuffles passing FU24's rule (≥ 2 of 3 wordings): {both} of {n} (p ≈ {(both + 1) / (n + 1):.3f}).", "",
          f"Moments ({n_m}, FU21's definition, caught in [m − 10, m + 60] s):", "",
          "| Arm | alerts kept | true | false / 10 min | moments caught | by true alerts |", "|---|---|---|---|---|---|"]
    arms = {**{f"wording {w}, FU16": G[w] for w in W}, **{f"wording {w}, FU24": calib(G[w], B[w]) for w in W},
            "mean of three (FU19)": mean_win(G, list(W), al),
            "mean of three, each calibrated": mean_win({w: calib(G[w], B[w]) for w in W}, list(W), al)}
    for name, win in arms.items():
        k = kept_of(al, win)
        c = sum(len(caught([a for a in k if a["video"] == v], M[v])) for v in DEV)
        ct = sum(len(caught([a for a in k if a["video"] == v and a["true"]], M[v])) for v in DEV)
        tr = sum(a["true"] for a in k)
        L.append(f"| {name} | {len(k)} | {tr} | {(len(k) - tr) / mins * 10:.2f} | {c} / {n_m} | {ct} |")
    Path("results/fusion/fu24_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
