"""E205: two rewordings of E204's motion-verb definitions (k2/EXPERIMENTS.md E205). GPU, then CPU scoring.

E204: defining taking / putting / holding by what changes between the two views lifts F1 above chance at 3 s by +0.032
(+0.024 … +0.041) over E203. Adoption needs 2 of 3 wordings: here the same idea in two other wordings, written before
any of their looks; nothing else changes (E203's two frames at 320, 1 s apart; a look every 2 s; no minimum).
`look A|B V [SECONDS]` → data/e185/e205_A|B/V.jsonl; `score` → results/understanding/e205_rewordings.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e203_two_frames import TWO, look  # noqa: E402
from e204_verb_defs import VERBS  # noqa: E402

WORDS = {
    "A": "Look at what changed from the first view to the second: say taking if a hand has just lifted or removed an object, "
         "putting if a hand has just placed or released an object, and holding only if the same object stays in the hand "
         "without moving.",
    "B": "Taking, putting and holding differ by motion across the two views: an object going from a surface or container "
         "into a hand is taking; an object going from a hand onto a surface or into a container is putting; an object in "
         "a hand in both views, not moving, is holding.",
}
PROMPTS = {k: TWO.replace(VERBS, VERBS + " " + w, 1) for k, w in WORDS.items()}
assert all(p != TWO for p in PROMPTS.values())


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    arms = {"two frames (E203)": "e203_two", "wording 1 (E204)": "e204_defs", "wording 2": "e205_A", "wording 3": "e205_B"}
    rng = np.random.default_rng(0)
    L = ["# E205: two rewordings of the motion-verb definitions (4B, 39 dev videos; objective)", "",
         "| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex, ms = {}, {}
    for name, d in arms.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        ms[name] = np.median([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {ms[name]:.2f} | {f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    base = "two frames (E203)"
    L += ["", "Per-video differences of F1 above chance against two frames without definitions (E203):"]
    met = {}
    for name in list(arms)[1:]:
        for tau in (1, 3):
            d = [ex[(name, tau)][v] - ex[(base, tau)][v] for v in V]
            lo, hi = boot(d)
            L.append(f"- {name}, τ {tau} s: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f})")
            if tau == 3:
                met[name] = lo > 0 and ms[name] <= 2.0
    new = sum(met[k] for k in ("wording 2", "wording 3"))
    L += ["", "Rule (EXPERIMENTS.md E205, fixed before): a wording is met if its difference at 3 s has an interval above 0 "
          "and its median look is ≤ 2.0 s. " + "; ".join(f"{k}: {'met' if v else 'not met'}" for k, v in met.items()) +
          f". Adoption (2 of 3 wordings, E204 included): {'met' if met['wording 1 (E204)'] and new >= 1 else 'not met'}."]
    Path("results/understanding/e205_rewordings.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        k = sys.argv[2]
        look(sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else None, PROMPTS[k], f"e205_{k}")
    else:
        score()
