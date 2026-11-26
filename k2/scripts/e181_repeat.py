"""E181: run-to-run noise of a live K2 run: E179 repeated (run `e179_live_r2`, data/e62/{v}_k2only_r2.jsonl)
(k2/EXPERIMENTS.md E181). L1 against the author's onsets for both runs and per-onset agreement; note delays.
Writes results/understanding/e181_repeat.md.
Usage: uv run python scripts/e181_repeat.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e174_onset_rescore import TAUS, obs_class, step_class  # noqa: E402
from e178_live_free import M, VIDS  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import questions  # noqa: E402
from onset_author_check import EXCLUDE, LAB  # noqa: E402


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    cls = {i: step_class(re.search(r'"(.+)"', clips[i]["question"])[1]) for i in au}
    obsv = [i for i in au if cls[i]]
    runs = {"e179_live": ("E179", "_k2only"), "e179_live_r2": ("E181 (repeat)", "_k2only_r2")}
    mem = {r: {v: json.loads((RUNS / r / M / f"{v}.memory.json").read_text())["tracks"]["action"] for v in VIDS} for r in runs}
    L = ["# E181 — K2 alone live, repeated: run-to-run noise", "", "| Run | " + " | ".join(f"{t} s" for t in TAUS) + " | notes | note delay p95 (worst video) |",
         "|---|" + "---|" * (len(TAUS) + 2)]
    hit = {}
    for r, (nm, src) in runs.items():
        row = []
        for t in TAUS:
            h = {i: any(abs(e["t_start"] - au[i]) <= t and obs_class(e["text"]) == cls[i] for e in mem[r][qs[i]["video"]]) for i in obsv}
            row.append(sum(h.values()))
            if t == 5:
                hit[r] = h
        nd = {v: [json.loads(x)["note"]["delay_s"] for x in open(f"data/e62/{v}{src}.jsonl") if '"note"' in x] for v in VIDS}
        L.append(f"| {nm} | " + " | ".join(f"{x} / {len(obsv)}" for x in row) + f" | {sum(map(len, nd.values()))} | "
                 f"{max(np.percentile(d, 95) for d in nd.values()):.1f} s |")
    a, b = hit["e179_live"], hit["e179_live_r2"]
    both, one = sum(a[i] and b[i] for i in obsv), sum(a[i] != b[i] for i in obsv)
    diff = sum(b.values()) - sum(a.values())
    L += ["", f"At 5 s: hit in both runs {both}, in only one {one}, in neither {len(obsv) - both - one}. Repeat − E179: {diff:+d}.", "",
          f"Rule (EXPERIMENTS.md E181, fixed before): the E178 − E179 gap at 5 s (3 of 33) is within run-to-run noise if |repeat − E179| ≥ 3 "
          f"or ≥ 3 onsets flip between the runs ({abs(diff)}, {one}): {'met' if abs(diff) >= 3 or one >= 3 else 'not met'}."]
    Path("results/understanding/e181_repeat.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
