"""FU12: FU4's omission detector on K2 v4's live fine step log, with the dataset's own task graph (k2/EXPERIMENTS.md
FU12). CPU; no new calls. No API.

Stream: the live fine log (E100c's: three fused heads, causal 9 s average, the recipe's sub-steps), per dev video; the
oracle is the gold segments (perfect log, the ceiling). Graph: the recipe's CaptainCook4D task graph (parents = edges
into a step; START / END dropped), as FU10a. Edits (one per stream, as FU4's deletions): delete every segment of a step
that has a task-graph child later in the stream; event = the child's first segment start. No retiming: the deleted
step leaves a gap (FU4 shifted later calls back; segments keep their clock). Detector (FU4's raw): an alert when a
segment of a step starts and one of its parents has never appeared before; 60 s cooldown. Measures as FU4: false
alerts per 10 min on the unedited streams; event recall with an alert in [event − 10 s, event + 60 s]; alert precision
on the edited streams (alerts in the window / all alerts). Writes results/fusion/fu12_fine_alerts.md.
Usage: uv run python scripts/fusion/fu12_fine_alerts.py
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path[:0] = ["src", "scripts"]
from e100_fine_steps import DEV, GOLD, fine_logs  # noqa: E402
from k2_bench.understanding import clean  # noqa: E402

D = Path("data/datasets/captaincook4d")
TG = {"16": "scrambledeggs", "22": "herbomeletwithfriedtomatoes"}
COOL = 60


def parents():
    out = {}
    for rid, name in TG.items():
        g = json.load(open(D / "annotations" / "task_graphs" / f"{name}.json"))
        steps = {int(k): clean(v) for k, v in g["steps"].items() if v not in ("START", "END")}
        req = defaultdict(set)
        for a, b in g["edges"]:
            if a in steps and b in steps:
                req[steps[b]].add(steps[a])
        out[rid] = req
    return out


def alerts(stream, req):
    seen, out, last = set(), [], -1e9
    for t, s in stream:
        if req[s] - seen and t - last >= COOL:
            out.append(t)
            last = t
        seen.add(s)
    return out


def evaluate(streams, P):
    fa, mins, hits, n_ev, in_win, n_al = 0, 0.0, 0, 0, 0, 0
    for v, st in streams.items():
        req = P[v.split("_")[0]]
        fa += len(alerts(st, req))
        mins += (st[-1][0] - st[0][0]) / 60 if st else 0
        firsts = {}
        for t, s in st:
            firsts.setdefault(s, t)
        for p in sorted(firsts):
            kids = [c for c in firsts if p in req[c] and firsts[c] > firsts[p]]
            if not kids:
                continue
            ed = [(t, s) for t, s in st if s != p]
            ev = min(firsts[c] for c in kids)
            al = alerts(ed, req)
            n_ev += 1
            hits += any(ev - 10 <= a <= ev + 60 for a in al)
            in_win += sum(ev - 10 <= a <= ev + 60 for a in al)
            n_al += len(al)
    return {"fa10": fa / mins * 10, "events": n_ev, "recall": hits / max(n_ev, 1), "precision": in_win / max(n_al, 1)}


def main():
    P = parents()
    logs, _ = fine_logs()
    live = {v: [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])] for v in DEV}
    gold = {v: [(s["t_start"], clean(s["source_label"])) for s in sorted(GOLD[v], key=lambda s: s["t_start"])] for v in DEV}
    R = {"live fine log (K2 v4)": evaluate(live, P), "oracle (gold segments)": evaluate(gold, P)}
    L = ["# FU12 — FU4's omission detector on K2 v4's live fine step log, with the dataset's task graph", "",
         f"{len(DEV)} dev videos; deletions of a step with a later task-graph child, one per stream; detector FU4's raw, cooldown {COOL} s. Objective.", "",
         "| Stream | false alerts / 10 min (unedited) | deletions | recall ≤ 60 s | precision (edited) |", "|---|---|---|---|---|"]
    L += [f"| {k} | {r['fa10']:.2f} | {r['events']} | {r['recall']:.0%} | {r['precision']:.0%} |" for k, r in R.items()]
    r = R["live fine log (K2 v4)"]
    ok = r["recall"] >= 0.5 and r["fa10"] <= 1 and r["precision"] >= 0.7
    L += ["", f"Rule (EXPERIMENTS.md FU12, fixed before; FU4's): the omission path is viable on the fine log if the live stream has recall "
          f"≥ 50 % within 60 s at ≤ 1 false alert / 10 min and precision ≥ 70 %: {'met' if ok else 'not met'}."]
    Path("results/fusion/fu12_fine_alerts.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
