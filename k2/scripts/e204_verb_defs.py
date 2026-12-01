"""E204: the motion verbs defined by what changes between the two views (k2/EXPERIMENTS.md E204). GPU, then CPU scoring.

E203: two frames per look lift F1 above chance by +0.009 (−0.001 … +0.018), not met; the observer still says "holding"
during most takes and puts and never "putting". Here E203's prompt gains one sentence after the verb list, defining the
three verbs that differ only by motion; nothing else changes (two frames at 320, 1 s apart; a look every 2 s; merge rule
with no minimum). `look V [SECONDS]` → data/e185/e204_defs/V.jsonl; `score` → results/understanding/e204_verb_defs.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, verb_class, videos  # noqa: E402
from e203_two_frames import TWO, look  # noqa: E402

VERBS = "washing, holding, other."
DEFS = TWO.replace(VERBS, VERBS + " Compare the two views: taking means a hand picks something up or out between them; "
                   "putting means a hand sets something down or in; holding means the hands keep the same thing still in both.", 1)
assert DEFS != TWO


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    arms = {"one frame (E197)": "e189_cached2_2s", "two frames (E203)": "e203_two", "two frames + verb definitions": "e204_defs"}
    rng = np.random.default_rng(0)
    L = ["# E204: motion verbs defined by the change between the two views (4B, 39 dev videos; objective)", "",
         "| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s | take named during take | "
         "put named during put | looks during an action naming its class |", "|---|---|---|---|---|---|---|---|"]
    ex, ms = {}, {}
    for name, d in arms.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        k = {0: [0, 0], 1: [0, 0], "all": [0, 0]}
        for v in V:
            for r in R[v]:
                c = verb_class(r["text"].get("action", ""))
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under:
                    a = under[-1]
                    for key in ("all", a["c"]) if a["c"] in (0, 1) else ("all",):
                        k[key][0] += a["c"] in c
                        k[key][1] += 1
        ms[name] = np.median([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {ms[name]:.2f} | {f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} | "
                 f"{k[0][0] / k[0][1]:.1%} | {k[1][0] / k[1][1]:.1%} | {k['all'][0] / k['all'][1]:.1%} |")
    names = list(arms)
    L += ["", "Per-video differences of F1 above chance:"]
    lo3 = {}
    for b in names[:2]:
        for tau in (1, 3):
            d = [ex[(names[2], tau)][v] - ex[(b, tau)][v] for v in V]
            lo, hi = boot(d)
            lo3[(b, tau)] = lo
            L.append(f"- τ {tau} s: {names[2]} − {b}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f})")
    met = lo3[(names[1], 3)] > 0 and ms[names[2]] <= 2.0
    L += ["", f"Rule (EXPERIMENTS.md E204, fixed before): above chance at 3 s, definitions − E203 interval above 0, and median "
          f"look ≤ 2.0 s ({ms[names[2]]:.2f} s): {'met' if met else 'not met'}."]
    Path("results/understanding/e204_verb_defs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None, DEFS, "e204_defs")
    else:
        score()
