"""E214: E200's skip rule on the proposed look (k2/EXPERIMENTS.md E214). CPU; re-scores E204.

E200 (one frame): skipping looks whose thumbnail barely changed, never leaving more than 4 s without a look (frozen on
P03, confirmed on P04), beat dropping the same number of looks evenly. Here the same frozen rule (G 4 s, 50 % target)
on E204's looks (two frames + definitions, every 2 s), all 39 dev videos, against evenly dropping the same number per
video, in F1 above chance. GPU share is the kept looks × 1.81 s ÷ the video's length.
Writes results/understanding/e214_skip_new_look.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e196_min_event import entries  # noqa: E402
from e198_skip_static import evenly  # noqa: E402
from e200_skip_gap import kept  # noqa: E402

G = 4.0


def main():
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    R = {v: [json.loads(x) for x in open(OUT / "e204_defs" / f"{v}.jsonl")] for v in V}
    rng = np.random.default_rng(0)
    arms, share = {}, {}
    for v in V:
        z = dict(np.load(OUT / "signals" / f"{v}.npz")) | {"thumb": np.load(OUT / "signals_hand" / f"{v}.npz")["thumb"]}
        k = kept(R[v], z, G)
        arms.setdefault("all looks (every 2 s)", {})[v] = [r["t"] for r in R[v]]
        arms.setdefault("skip rule (E200, G 4 s)", {})[v] = k
        arms.setdefault("evenly, same number", {})[v] = evenly(R[v], len(k))
        arms.setdefault("every other look (every 4 s)", {})[v] = [r["t"] for r in R[v][::2]]
    ms = np.median([r["ms"] for v in V for r in R[v]]) / 1000
    L = ["# E214: E200's skip rule on the proposed look (E204's looks, 39 dev videos; objective)", "",
         "| Arm | looks kept | GPU share | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|---|"]
    ex = {}
    for name, keep in arms.items():
        E = {v: entries(R[v], set(keep[v]), 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        n = sum(len(keep[v]) for v in V) / sum(len(R[v]) for v in V)
        share[name] = sum(len(keep[v]) * ms for v in V) / sum(R[v][-1]["t"] + 2 for v in V)
        L.append(f"| {name} | {n:.0%} | {share[name]:.0%} | {f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    L += ["", "Per-video differences of F1 above chance:"]
    lo = None
    for a, b in (("skip rule (E200, G 4 s)", "evenly, same number"), ("skip rule (E200, G 4 s)", "all looks (every 2 s)"),
                 ("skip rule (E200, G 4 s)", "every other look (every 4 s)")):
        for tau in (1, 3):
            d = [ex[(a, tau)][v] - ex[(b, tau)][v] for v in V]
            l, h = boot(d)
            if b == "evenly, same number" and tau == 3:
                lo = l
            L.append(f"- {a} − {b}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    L += ["", "Rule (EXPERIMENTS.md E214, fixed before): the skip rule carries over to the proposed look if skip − evenly at "
          f"3 s has an interval above 0: {'met' if lo > 0 else 'not met'}."]
    Path("results/understanding/e214_skip_new_look.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
