"""FU29: the confirming look must see the parent step in two windows, not one (k2/EXPERIMENTS.md FU29). CPU.

FU16's stored per-window P(yes); a parent's score becomes its second-highest window (one window: that one). Chance
control: a random non-highest window in place of the second-highest, 500 draws per wording. Also FU21's moments and the
three-wording mean against FU19. Writes results/fusion/fu29_second.md. Usage: uv run python scripts/fusion/fu29_second.py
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
from fu19_ensemble import RUNS, W, mean_win, score  # noqa: E402
from fu21_moments import caught, moments  # noqa: E402
from fu24_check import kept_of  # noqa: E402


def second(G):
    return {q: {p: [sorted(xs)[-2] if len(xs) > 1 else xs[0]] if xs else [] for p, xs in d.items()} for q, d in G.items()}


def rand_other(G, rng):
    out = {}
    for q, d in G.items():
        out[q] = {}
        for p, xs in d.items():
            if len(xs) > 1:
                i = int(np.argmax(xs))
                out[q][p] = [xs[rng.choice([j for j in range(len(xs)) if j != i])]]
            else:
                out[q][p] = list(xs)
    return out


def main():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    P = parents()
    M = {v: moments(v, P[v.split("_")[0]]) for v in DEV}
    n_m = sum(len(m) for m in M.values())
    rng = np.random.default_rng(0)
    L = ["# FU29: parent step seen in two windows (second-highest window P(yes)), CaptainCook4D dev; truth objective", "",
         f"{len(al)} alerts ({sum(a['true'] for a in al)} true), {mins:.0f} min.", "",
         "| Wording | FU16: true kept, false / 10 min, AUROC | FU29 | better | random non-highest window: draws with gain ≥ FU29's (of 500) | met |",
         "|---|---|---|---|---|---|"]
    met = 0
    for w in W:
        r0, r1 = score(al, mins, G[w]), score(al, mins, second(G[w]))
        better = r1["true"] > r0["true"] and r1["fa10"] <= r0["fa10"] + 1e-9
        gain = r1["true"] - r0["true"]
        ge = sum(score(al, mins, rand_other(G[w], rng))["true"] - r0["true"] >= gain for _ in range(500)) if better else None
        ok = better and ge <= 25
        met += ok
        L.append(f"| {w} | {r0['true']}, {r0['fa10']:.2f}, {r0['auroc']:.3f} | {r1['true']}, {r1['fa10']:.2f}, {r1['auroc']:.3f} | "
                 f"{'yes' if better else 'no'} | {'' if ge is None else ge} | {'met' if ok else 'not met'} |")
    L += ["", f"Rule (EXPERIMENTS.md FU29, fixed before): ≥ 2 of 3 wordings better than FU16 and beating random windows in "
          f"≥ 95 % of draws: {'met' if met >= 2 else 'not met'} ({met} of 3).", "",
          f"Moments ({n_m}, FU21's definition):", "",
          "| Arm | true kept | false / 10 min | AUROC | moments caught | by true alerts |", "|---|---|---|---|---|---|"]
    arms = {"FU19 (mean of three, highest window)": mean_win(G, list(W), al),
            "FU29 mean of three (second-highest)": mean_win({w: second(G[w]) for w in W}, list(W), al)}
    for name, win in arms.items():
        r, k = score(al, mins, win), kept_of(al, win)
        c = sum(len(caught([a for a in k if a["video"] == v], M[v])) for v in DEV)
        ct = sum(len(caught([a for a in k if a["video"] == v and a["true"]], M[v])) for v in DEV)
        L.append(f"| {name} | {r['true']} | {r['fa10']:.2f} | {r['auroc']:.3f} | {c} / {n_m} | {ct} |")
    Path("results/fusion/fu29_second.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
