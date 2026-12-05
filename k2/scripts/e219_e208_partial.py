"""E219: E208's 14 finished videos scored against E204 on the same videos (k2/EXPERIMENTS.md E219). CPU; exploratory.

E208 (a Hands line: what the hands hold in each view; take / put read from it) was aborted on speed after 14 of 39
videos. Here the same scoring as E208's `score`, on those 14 only. Writes results/understanding/e219_e208_partial.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e208_hands_line import hand_events, hands  # noqa: E402


def main():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = [v for v in videos() if (OUT / "e208_hands" / f"{v}.jsonl").exists()]
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    R = {d: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V} for d in ("e204_defs", "e208_hands")}
    base = {d: {v: entries(R[d][v], {r["t"] for r in R[d][v]}, 0.0) for v in V} for d in R}
    arms = {"E204 (two frames + definitions)": base["e204_defs"], "+ Hands line, the verb alone": base["e208_hands"],
            "+ Hands line, the verb and the hands' take / put": {
                v: sorted(base["e208_hands"][v] + hand_events(R["e208_hands"][v]), key=lambda e: e["t_start"]) for v in V}}
    rng = np.random.default_rng(0)
    L = [f"# E219: E208's finished videos scored ({len(V)} dev videos; objective, exploratory)", "",
         "| Arm | events / video | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex = {}
    for name, E in arms.items():
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R["e204_defs"][v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        L.append(f"| {name} | {np.mean([len(E[v]) for v in V]):.0f} | {f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    rows = [r for v in V for r in R["e208_hands"][v]]
    L += ["", f"Median look {np.median([r['ms'] for r in rows]) / 1000:.2f} s; Hands line read on "
          f"{np.mean([hands(r) is not None for r in rows]):.0%} of looks.", "", "Per-video differences against E204:"]
    a = list(arms)[0]
    for x in list(arms)[1:]:
        for tau in (1, 3):
            d = [ex[(x, tau)][v] - ex[(a, tau)][v] for v in V]
            lw, h = boot(d)
            L.append(f"- {x}, τ {tau} s: {np.mean(d):+.3f} ({lw:+.3f} … {h:+.3f})")
    Path("results/understanding/e219_e208_partial.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
