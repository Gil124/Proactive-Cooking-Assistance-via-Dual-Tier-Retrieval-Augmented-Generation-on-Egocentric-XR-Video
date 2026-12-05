"""FU20: a threshold with a stated false-alert budget (Learn-then-Test) for the omission-alert look (k2/EXPERIMENTS.md FU20).
CPU only: FU19's scores (FU16's stored P(yes)).

Per held-out video, on the other videos: thresholds from strict to lax in a fixed sequence; one passes if the one-sided
90 % exact Poisson upper bound of its false alerts per 10 min (other videos' minutes) is ≤ ALPHA; the laxest threshold
before the first failure is used on the held-out video. Writes results/fusion/fu20_budget.md.
Usage: uv run --with scipy python scripts/fusion/fu20_budget.py
"""
import json
import sys
from pathlib import Path

from scipy.stats import chi2

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import threshold  # noqa: E402
from fu13_alert_look import DEV, fine_logs  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, mean_win  # noqa: E402

ALPHA, DELTA = 0.25, 0.10


def ucb(k, mins):
    """One-sided (1 − DELTA) exact Poisson upper bound on false alerts per 10 min."""
    return chi2.ppf(1 - DELTA, 2 * k + 2) / 2 / mins * 10


def ltt(al, ks, mins_v, v):
    other = [a for a in al if a["video"] != v]
    m = sum(x for u, x in mins_v.items() if u != v)
    cand = sorted({ks[a["qid"]] for a in other}, reverse=True)
    best = max(cand) + 1e-9  # strict: drop every alert
    for t in cand:  # strict → lax; stop at the first failure
        if ucb(sum(1 for a in other if ks[a["qid"]] >= t and not a["true"]), m) > ALPHA:
            break
        best = t
    return best


def main():
    A = alerts()
    logs, _ = fine_logs()
    mins_v = {v: (max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV}
    mins = sum(mins_v.values())
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    raw_true = sum(a["true"] for a in al)
    vids = sorted({a["video"] for a in al})
    S = {"mean of the three wordings (FU19 score)": mean_win(G, list(W), al)}
    S.update({f"wording {w} alone": G[w] for w in W})
    L = ["# FU20: omission-alert look with a Learn-then-Test false-alert budget (CaptainCook4D dev; truth objective)", "",
         f"{len(al)} alerts ({raw_true} true), {mins:.0f} min. Budget α = {ALPHA} false alerts / 10 min "
         f"({ALPHA * 6:.1f} per hour), bound at {1 - DELTA:.0%}, exact Poisson; per held-out video, fitted on the others.", "",
         "| Score, threshold rule | true kept (of %d) | false / 10 min | false / hour | videos over budget | thresholds (range) |" % raw_true,
         "|---|---|---|---|---|---|"]
    out = {}
    for name, win in S.items():
        ks = {a["qid"]: 1 - min(max(win[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
        for tn, fit in (("budget (LTT)", lambda v: ltt(al, ks, mins_v, v)),
                        ("balanced acc. (FU16)", lambda v: threshold([a for a in al if a["video"] != v], ks))):
            th = {v: fit(v) for v in vids}
            kept = [a for a in al if ks[a["qid"]] >= th[a["video"]]]
            tr = sum(a["true"] for a in kept)
            fa_v = {v: sum(1 for a in kept if a["video"] == v and not a["true"]) for v in vids}
            over = sum(fa_v[v] / mins_v[v] * 10 > ALPHA for v in vids)
            fa10 = (len(kept) - tr) / mins * 10
            out[(name, tn)] = (tr, fa10)
            L.append(f"| {name}, {tn} | {tr} ({tr / raw_true:.0%}) | {fa10:.2f} | {fa10 * 6:.1f} | {over} of {len(vids)} | "
                     f"{min(th.values()):.3f} … {max(th.values()):.3f} |")
    tr, fa10 = out[("mean of the three wordings (FU19 score)", "budget (LTT)")]
    met = fa10 <= ALPHA and tr >= 0.75 * raw_true
    L += ["", f"Rule (EXPERIMENTS.md FU20, fixed before): three-wording mean with the budget threshold, false / 10 min ≤ {ALPHA} "
          f"({fa10:.2f}) and ≥ 75 % of true alerts kept ({tr / raw_true:.0%}): {'met' if met else 'not met'}.",
          "", "Videos over budget: a single false alert in a short video exceeds 0.25 / 10 min; the bound is on the rate "
          "pooled over videos, not per video."]
    Path("results/fusion/fu20_budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
