"""AG08: can K2 start a cooking timer? "Food into a pan or pot" events on HD-EPIC (Notes/26 §4 AG08). CPU.

Gold: P03 / P04 narrations with a verb in POUR and a noun naming a vessel. K2: looks whose ACTION verb is pouring,
adding or putting and whose action text names a vessel; detections within MERGE s count once. One-to-one matching
within [−2, +5] s of a gold start; chance = detections shifted circularly per video (100 shifts, seed 0).
Writes results/agent/ag08_pan_events.md.
Usage (from k2/): uv run python scripts/agent/ag08_pan_events.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts/agent"]
from ag02_pauses import RUNS, verb  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

POUR = {"pour", "add", "put", "place", "transfer", "tip", "empty"}
VESSEL = re.compile(r"\b(pan|pans|pot|pots|wok|saucepan|saucepans|frying pan|frypan)\b", re.I)
K2VERB = {"pouring", "adding", "putting"}
WIN, MERGE = (-2.0, 5.0), 4.0


def gold():
    out = {}
    for n in hd_epic.narrations():
        if n["participant_id"] in ("P03", "P04") and set(n["verbs"]) & POUR and any(VESSEL.search(x) for x in n["nouns"]):
            out.setdefault(n["video_id"], []).append(n["start_timestamp"])
    return {v: sorted(t) for v, t in out.items()}


def detections(rows):
    out = []
    for r in rows:
        if verb(r) in K2VERB and VESSEL.search(r["text"].get("action") or ""):
            if not out or r["t"] - out[-1] > MERGE:
                out.append(r["t"])
    return out


def match(det, g):
    used, hit = set(), 0
    for d in det:
        j = next((j for j, x in enumerate(g) if j not in used and x + WIN[0] <= d <= x + WIN[1]), None)
        if j is not None:
            used.add(j)
            hit += 1
    return hit


def main():
    G = gold()
    L = ["# AG08: can K2 start a cooking timer? \"Food into a pan or pot\" on HD-EPIC", "",
         f"HD-EPIC dev (P03, P04): {sum(map(len, G.values()))} gold events in {len(G)} videos; window [{WIN[0]:+.0f}, {WIN[1]:+.0f}] s. Objective.", "",
         "| Run | detections | gold | matched | recall | precision | chance recall |", "|---|---|---|---|---|---|---|"]
    ok = {}
    rng = np.random.default_rng(0)
    for name, run in RUNS.items():
        nd = ng = nh = 0
        ch = []
        for f in sorted(Path(f"data/e185/{run}").glob("P0[34]-*.jsonl")):
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            g, det = G.get(f.stem, []), detections(rows)
            end = rows[-1]["t"] if rows else 1.0
            nd, ng, nh = nd + len(det), ng + len(g), nh + match(det, g)
            ch.append([match(sorted((np.array(det) + s) % end), g) for s in rng.uniform(0, end, 100)])
        rec, prec = nh / max(ng, 1), nh / max(nd, 1)
        crec = float(np.sum(np.mean(ch, 1))) / max(ng, 1) if ch else 0.0
        ok[name] = rec >= 0.5 and prec >= 0.5 and rec - crec >= 0.20
        L.append(f"| {name} | {nd} | {ng} | {nh} | {rec:.0%} | {prec:.0%} | {crec:.0%} |")
    n = sum(ok[k] for k in list(RUNS)[:3])
    L += ["", f"Rule (Notes/26 AG08, fixed before running): recall ≥ 50 %, precision ≥ 50 %, recall ≥ chance + 20 points, under ≥ 2 of 3 "
          f"wordings: met under {n} of 3: {'met' if n >= 2 else 'not met'}."]
    Path("results/agent/ag08_pan_events.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
