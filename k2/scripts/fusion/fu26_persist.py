"""FU26: omission alerts wait until their trigger segment has lasted k seconds, with FU19's look (k2/EXPERIMENTS.md FU26).
CPU only: cached live fine log (fu_cache.py), FU16's stored P(yes) averaged over the three wordings (FU19).

An alert fires at t_start + k of its trigger segment and is dropped if the segment lasts < k s; kept if also FU19's keep
score ≥ its threshold. (k, threshold) chosen jointly per held-out video for balanced accuracy on the other videos (ties:
smaller k, then threshold nearest 0.5). Truth (FU16's) at the delayed time. Writes results/fusion/fu26_persist.md.
Usage: uv run python scripts/fusion/fu26_persist.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import fu_cache  # noqa: E402

fu_cache.install()
from fu13_alert_look import DEV, fine_logs, parents  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, mean_win  # noqa: E402
from fu21_moments import caught, gold_starts, moments  # noqa: E402

KS = (0, 3, 6, 9, 12, 20)


def bal(items):
    """items: (true?, kept?) → balanced accuracy (true kept, false dropped)."""
    t = [k for g, k in items if g]
    f = [not k for g, k in items if not g]
    return (np.mean(t) + np.mean(f)) / 2 if t and f else 0.5


def main():
    P = parents()
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    win = mean_win(G, list(W), al)
    ks = {a["qid"]: 1 - min(max(win[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    for a in al:
        seg = [s for s in logs[a["video"]] if abs(s["t_start"] - a["t"]) < 1e-6 and str(s["text"]) == a["step"]]
        assert len(seg) == 1, a["qid"]
        a["n"] = seg[0]["n"]
        st = gold_starts(a["video"])
        a["truth"] = {k: any(not any(x < a["t"] + k for x in st.get(p, [])) for p in a["missing"]) for k in KS}
    vids = sorted({a["video"] for a in al})

    def fit(v):
        other = [a for a in al if a["video"] != v]
        cand = sorted({ks[a["qid"]] for a in other})
        ths = [0.5] + [(x + y) / 2 for x, y in zip(cand, cand[1:])] + [cand[0] - 1e-9, cand[-1] + 1e-9]
        best = None
        for k in KS:
            for th in ths:
                b = bal([(a["truth"][k], a["n"] >= k and ks[a["qid"]] >= th) for a in other])
                key = (b, -k, -abs(th - 0.5))
                if best is None or key > best[0]:
                    best = (key, k, th)
        return best[1], best[2]

    def evaluate(choice):
        kept = [(a, choice[a["video"]][0]) for a in al if a["n"] >= choice[a["video"]][0] and ks[a["qid"]] >= choice[a["video"]][1]]
        tr = sum(a["truth"][k] for a, k in kept)
        mom = sum(len(caught([{"t": a["t"] + k} for a, k in kept if a["video"] == v and a["truth"][k]], moments(v, P[v.split("_")[0]])))
                  for v in DEV)
        return {"n": len(kept), "true": tr, "fa10": (len(kept) - tr) / mins * 10, "mom": mom,
                "delay": float(np.median([k for _, k in kept])) if kept else 0.0}

    from e172_error_pyes import threshold
    fu19 = {v: (0, threshold([a for a in al if a["video"] != v], ks)) for v in vids}
    ch = {v: fit(v) for v in vids}
    R = {"FU19 (k = 0, look only)": evaluate(fu19), "FU26 (k and look, held out)": evaluate(ch)}
    for k in (3, 6, 12):
        R[f"fixed k = {k}, FU19's look threshold (reported)"] = evaluate({v: (k, fu19[v][1]) for v in vids})
    raw_true = sum(a["true"] for a in al)
    L = ["# FU26: omission alerts wait for their trigger to last k s, with FU19's look (CaptainCook4D dev; truth objective)", "",
         f"{len(al)} raw alerts ({raw_true} true at k = 0), {mins:.0f} min; FU21's 23 critical moments. Chosen k per held-out "
         f"video: {', '.join(f'{v} {ch[v][0]}' for v in vids)}.", "",
         "| Arm | kept | true | false / 10 min | precision | moments by true alerts (of 23) | median delay (s) |", "|---|---|---|---|---|---|---|"]
    L += [f"| {k} | {r['n']} | {r['true']} | {r['fa10']:.2f} | {r['true'] / max(r['n'], 1):.0%} | {r['mom']} | {r['delay']:.0f} |"
          for k, r in R.items()]
    a, b = R["FU19 (k = 0, look only)"], R["FU26 (k and look, held out)"]
    met = (b["fa10"] < a["fa10"] - 1e-9 and b["true"] >= a["true"]) or (b["true"] > a["true"] and b["fa10"] <= a["fa10"] + 1e-9)
    L += ["", f"Rule (EXPERIMENTS.md FU26, fixed before): fewer false alerts at ≥ as many true, or more true at ≤ false, "
          f"against FU19: {'met' if met else 'not met'}."]
    Path("results/fusion/fu26_persist.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
