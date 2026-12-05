"""AG09: can K2's FOOD state ("eggs in the pan") start a cooking timer? (Notes/26 §4 AG09). CPU.

Gold: step_times of P03 / P04 recipe steps whose text matches COOK, merged when ≤ MERGE s apart. K2 state: FOOD names a
vessel; a state start = the first look of 2 such looks within 3 consecutive looks. Interval caught if a start falls in
[start − 10, end]; onset error = start − interval start; state precision = state looks within ± 10 s of an interval.
Writes results/agent/ag09_pan_state.md.
Usage (from k2/): uv run python scripts/agent/ag09_pan_state.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts/agent"]
from ag02_pauses import RUNS  # noqa: E402
from ag08_pan_events import VESSEL  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

COOK = re.compile(r"(fry|cook|simmer|boil|saut|scramble|toast)", re.I)
MERGE, SLACK = 60.0, 10.0


def gold():
    rec = json.loads((hd_epic.ROOT / "annotations" / "high-level" / "complete_recipes.json").read_text())
    segs = {}
    for r in rec.values():
        if r["participant"] not in ("P03", "P04"):
            continue
        cook = {k for k, s in r["steps"].items() if COOK.search(s)}
        for cap in r["captures"]:
            for k, ts in cap["step_times"].items():
                if k in cook:
                    for x in ts:
                        segs.setdefault(x["video"], []).append((x["start"], x["end"]))
    out = {}
    for v, ss in segs.items():
        m = []
        for a, b in sorted(ss):
            if m and a - m[-1][1] <= MERGE:
                m[-1][1] = max(m[-1][1], b)
            else:
                m.append([a, b])
        out[v] = m
    return out


def state(rows):
    on = [bool(VESSEL.search(r["text"].get("food") or "")) for r in rows]
    starts, active = [], False
    for i in range(len(rows)):
        w = on[i:i + 3]
        if on[i] and sum(w) >= 2 and not active:
            starts.append(rows[i]["t"])
            active = True
        elif not any(on[i:i + 3]):
            active = False
    return starts, [r["t"] for r, o in zip(rows, on) if o]


def main():
    G = gold()
    L = ["# AG09: can K2's FOOD state (\"eggs in the pan\") start a cooking timer?", "",
         f"HD-EPIC dev (P03, P04): {sum(map(len, G.values()))} gold cooking intervals in {len(G)} videos. Objective.", "",
         "| Run | intervals caught | median onset error (s) | state looks | state precision |", "|---|---|---|---|---|"]
    ok = {}
    for name, run in RUNS.items():
        caught, errs, inside, total, n = 0, [], 0, 0, 0
        for f in sorted(Path(f"data/e185/{run}").glob("P0[34]-*.jsonl")):
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            st, looks = state(rows)
            iv = G.get(f.stem, [])
            n += len(iv)
            for a, b in iv:
                hit = [s for s in st if a - SLACK <= s <= b]
                if hit:
                    caught += 1
                    errs.append(hit[0] - a)
            total += len(looks)
            inside += sum(any(a - SLACK <= t <= b + SLACK for a, b in iv) for t in looks)
        rc, me, pr = caught / max(n, 1), float(np.median(errs)) if errs else float("nan"), inside / max(total, 1)
        ok[name] = rc >= 0.5 and me <= 30 and pr >= 0.5
        L.append(f"| {name} | {caught} / {n} ({rc:.0%}) | {me:+.0f} | {total} | {pr:.0%} |")
    k = sum(ok[x] for x in list(RUNS)[:3])
    L += ["", f"Rule (Notes/26 AG09, fixed before running): ≥ 50 % of intervals caught, median onset error ≤ 30 s, state precision ≥ 50 %, "
          f"under ≥ 2 of 3 wordings: met under {k} of 3: {'met' if k >= 2 else 'not met'}."]
    Path("results/agent/ag09_pan_state.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
