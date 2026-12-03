"""E208: the observer first says what the hands hold in each of the two views (k2/EXPERIMENTS.md E208). GPU, then CPU.

E207's audit (results/understanding/e208_audit_e207.md): with two frames + the motion-verb definitions, the observer
still loses 60 % of the actions; during puts it says "holding" (825 looks) or "taking" (573) more than "putting" (211).
Here E204's prompt asks first for a Hands line: what the hands hold in the first view, then in the second. Written
before the verb, it may steer the verb; it also gives a take or put directly: nothing → X is "taking X", X → nothing is
"putting X", added to K2's events as E202 did across looks (here within one look, 1 s apart). Everything else as E204
(two frames at 320, 1 s apart, a look every 2 s, no minimum).
`look V [SECONDS]` → data/e185/e208_hands/V.jsonl; `score` → results/understanding/e208_hands_line.md.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, videos  # noqa: E402
from e203_two_frames import look  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

HANDS = DEFS.replace("in exactly three lines, in this order:\n\n", "in exactly four lines, in this order:\n\nHands: what the "
                     "hands hold in the first view, then in the second view, in at most 10 words, for example: Hands: "
                     "nothing; then a knife\n\n", 1).replace(
    "in exactly three lines:\nFood:", "in exactly four lines:\nHands: what they hold in the first view; then in the second\nFood:", 1)
assert HANDS.count("Hands:") == 3 and "three lines" not in HANDS
EMPTY = re.compile(r"^\s*(nothing|none|empty|no\b|free)", re.I)


def hands(r):
    """(before, now) from the Hands line: an object's name, or None for empty hands; None if the line is missing."""
    m = re.search(r"(?im)^\s*hands\s*:\s*(.+)$", r["text"].get("raw", ""))
    if not m or ";" not in m.group(1):
        return None
    a, b = (x.strip(" .") for x in m.group(1).split(";", 1))
    b = re.sub(r"(?i)^then\s+", "", b)
    name = lambda s: None if EMPTY.match(s) else re.sub(r"(?i)^(a|an|the|some)\s+", "", s).split(",")[0]  # noqa: E731
    return name(a), name(b)


def hand_events(rows):
    out = []
    for r in rows:
        h = hands(r)
        if h and h[0] is None and h[1]:
            out.append({"t_start": r["t"], "text": f"taking {h[1]}"})
        elif h and h[0] and h[1] is None:
            out.append({"t_start": r["t"], "text": f"putting {h[0]}"})
    return out


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    R = {d: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V} for d in ("e204_defs", "e208_hands")}
    base = {d: {v: entries(R[d][v], {r["t"] for r in R[d][v]}, 0.0) for v in V} for d in R}
    arms = {"E204 (two frames + definitions)": base["e204_defs"], "+ Hands line, the verb alone": base["e208_hands"],
            "+ Hands line, the verb and the hands' take / put": {
                v: sorted(base["e208_hands"][v] + hand_events(R["e208_hands"][v]), key=lambda e: e["t_start"]) for v in V}}
    rng = np.random.default_rng(0)
    L = ["# E208: the observer first says what the hands hold in each view (4B, 39 dev videos; objective)", "",
         "| Arm | events / video | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex = {}
    for name, E in arms.items():
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R["e204_defs"][v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        L.append(f"| {name} | {np.mean([len(E[v]) for v in V]):.0f} | {f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    rows = [r for v in V for r in R["e208_hands"][v]]
    ms = np.median([r["ms"] for r in rows]) / 1000
    parsed = np.mean([hands(r) is not None for r in rows])
    L += ["", f"Median look {ms:.2f} s (E204 {np.median([r['ms'] for v in V for r in R['e204_defs'][v]]) / 1000:.2f} s); "
          f"Hands line read on {parsed:.0%} of looks.", "", "Per-video differences of F1 above chance against E204:"]
    a, b, c = arms
    lo = {}
    for x in (b, c):
        for tau in (1, 3):
            d = [ex[(x, tau)][v] - ex[(a, tau)][v] for v in V]
            l, h = boot(d)
            lo[(x, tau)] = l
            L.append(f"- {x}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    met = lo[(c, 3)] > 0 and ms <= 2.0
    L += ["", f"Rule (EXPERIMENTS.md E208, fixed before): the verb and the hands' take / put − E204 at 3 s, interval above 0, "
          f"and median look ≤ 2.0 s: {'met' if met else 'not met'}."]
    Path("results/understanding/e208_hands_line.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None, HANDS, "e208_hands")
    else:
        score()
