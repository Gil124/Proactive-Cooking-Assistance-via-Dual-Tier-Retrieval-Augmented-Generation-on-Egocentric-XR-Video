"""E202 check (after the rule, disclosed): F1 above chance for E197 / E199 / E202's arms (k2/EXPERIMENTS.md E202).

Take and put are about 11 actions a minute, so frequent take / put events score well at random times. For each arm and
video: F1 minus the mean F1 of the same events circularly shifted by 20 random offsets (30 s from either end), at τ 1 and
3 s; per-video paired differences of that excess. Writes results/understanding/e202_chance.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e196_min_event import entries  # noqa: E402
from e202_hand_transitions import transitions  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402


def excess(E, acts, T, tau, rng):
    real = f1(*match(E, acts, tau))
    sh = np.mean([f1(*match([{**e, "t_start": (e["t_start"] + o) % T} for e in E], acts, tau)) for o in rng.uniform(30, T - 30, 20)])
    return real, sh


def main():
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    load = lambda d: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}  # noqa: E731
    cur, dense, live = load("e189_current"), load("e189_cached2_2s"), load("e199_live")
    ent = lambda R, m, s=1: {v: entries(R[v], {r["t"] for r in R[v][::s]}, m) for v in V}  # noqa: E731
    base = ent(live, 0.0)
    arms = {"K2 v3 (every 4 s, 3 s minimum)": (ent(cur, 3.0), cur), "E197 dense (2 s grid)": (ent(dense, 0.0), dense),
            "E197 dense, every other look": (ent(dense, 0.0, 2), dense), "E199 live": (base, live),
            "E202 live + hand transitions": ({v: base[v] + transitions(live[v]) for v in V}, live),
            "E202 live + take / put at every look (spam)": ({v: base[v] + [{"t_start": r["t"], "text": "taking x" if i % 2 else "putting x"}
                                                                          for i, r in enumerate(live[v])] for v in V}, live)}
    rng = np.random.default_rng(0)
    L = ["# F1 above chance (events shifted to random times), 39 dev videos", "",
         "| Arm | F1 1 s | chance 1 s | above chance 1 s | F1 3 s | chance 3 s | above chance 3 s |", "|---|---|---|---|---|---|---|"]
    ex = {}
    for n, (E, R) in arms.items():
        cells = []
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(n, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
            cells += [np.mean([rs[v][0] for v in V]), np.mean([rs[v][1] for v in V]), np.mean(list(ex[(n, tau)].values()))]
        L.append(f"| {n} | " + " | ".join(f"{x:.3f}" for x in cells) + " |")
        print(n, flush=True)
    L += ["", "Per-video differences of F1 above chance (mean, 95 % interval):"]
    names = list(arms)
    for a, b in [(1, 0), (3, 0), (2, 0), (4, 3), (5, 3)]:
        for tau in (1, 3):
            d = [ex[(names[a], tau)][v] - ex[(names[b], tau)][v] for v in V]
            lo, hi = boot(d)
            L.append(f"- τ {tau} s: {names[a]} − {names[b]}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f})")
    Path("results/understanding/e202_chance.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
