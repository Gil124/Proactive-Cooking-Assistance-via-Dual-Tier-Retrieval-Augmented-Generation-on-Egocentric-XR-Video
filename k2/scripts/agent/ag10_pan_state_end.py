"""AG10: does the food-in-pan state end when cooking ends? (Notes/26 §4 AG10). CPU.

AG09's gold intervals and state; an episode runs from a state start to the last state look before a gap ≥ GAP s.
For each gold interval caught (a start in [start − 10, end]), end error = episode end − interval end.
Writes results/agent/ag10_pan_state_end.md.
Usage (from k2/): uv run python scripts/agent/ag10_pan_state_end.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts/agent"]
from ag02_pauses import RUNS  # noqa: E402
from ag09_pan_state import SLACK, gold, state  # noqa: E402

GAP = 60.0


def episodes(rows):
    starts, looks = state(rows)
    out = []
    for s in starts:
        if out and s <= out[-1][1] + GAP:
            continue
        end = s
        for t in looks:
            if t > end + GAP:
                break
            if t >= s:
                end = t
        out.append((s, end))
    return out


def main():
    G = gold()
    L = ["# AG10: does the food-in-pan state end when cooking ends?", "",
         f"HD-EPIC dev (P03, P04); episodes end at the last state look before a {GAP:.0f} s gap. Objective.", "",
         "| Run | intervals caught | median end error (s) | median |end error| (s) | ending > 60 s late |", "|---|---|---|---|---|"]
    ok = {}
    for name, run in RUNS.items():
        err = []
        for f in sorted(Path(f"data/e185/{run}").glob("P0[34]-*.jsonl")):
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            ep = episodes(rows)
            for a, b in G.get(f.stem, []):
                e = next((e for e in ep if a - SLACK <= e[0] <= b), None)
                if e:
                    err.append(e[1] - b)
        err = np.array(err)
        mae, late = float(np.median(np.abs(err))), float(np.mean(err > 60))
        ok[name] = mae <= 30 and late <= 0.2
        L.append(f"| {name} | {len(err)} | {np.median(err):+.0f} | {mae:.0f} | {late:.0%} |")
    k = sum(ok[x] for x in list(RUNS)[:3])
    L += ["", f"Rule (Notes/26 AG10, fixed before running): median |end error| ≤ 30 s and ≤ 20 % ending > 60 s late, under ≥ 2 of 3 "
          f"wordings: met under {k} of 3: {'met' if k >= 2 else 'not met'}."]
    Path("results/agent/ag10_pan_state_end.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
