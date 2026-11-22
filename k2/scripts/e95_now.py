"""E95: the reader told to answer *now* from the lines at or before the asked time (k2/EXPERIMENTS.md E95). CPU, no reads.

`now` answers and their 9B judgements from `.Lqwen359bmlx4bitsm` (K2_SINGLE=1 K2_NOW=2) vs the reference read
`.Lqwen359bmlx4bits` (E92 / E93), on `e70_trig_step` (primary) and `e93_live`; paired video bootstrap (10,000 resamples,
seed 0). Also the share of "unknown" answers. Writes results/understanding/e95_now.md.
E95b: E95_RUNS=e94_gate,e93_live writes e95b_now.md with the E95b rule on the first run.
Usage: [E95_RUNS=a,b] uv run python scripts/e95_now.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e94_frames import _now  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
RUNS_E95 = os.environ.get("E95_RUNS", "e70_trig_step,e93_live").split(",")
TAG = "e95" if RUNS_E95[0] == "e70_trig_step" else "e95b"
SLUGS = {"reference (one per call)": "Lqwen359bmlx4bits", "latest lines first (E95)": "Lqwen359bmlx4bitsm"}


def main():
    qs = [q for q in questions("dev") if q["type"] == "now"]
    vids = sorted({q["video"] for q in qs})
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    L = ["# E95 — *now* answered from the lines at or before the asked time" + (" (E95b replication)" if TAG == "e95b" else ""), "",
         f"{len(qs)} *now* questions, 14 dev videos; 9B reader one question per call; scored by the 9B judge (model-judged).", "",
         "| Memory | reference *now* | E95 *now* | difference | 95 % interval (videos resampled) | unknown: reference / E95 |",
         "|---|---|---|---|---|---|"]
    out = {}
    for run in RUNS_E95:
        res = {s: {v: json.load(open(RUNS / run / M / f"{v}.understanding.{s}.json")) for v in vids} for s in SLUGS.values()}
        a, b = (summarise(qs, res[s])["now"] for s in SLUGS.values())
        d = np.array([_now(qs, res["Lqwen359bmlx4bitsm"], p, summarise) - _now(qs, res["Lqwen359bmlx4bits"], p, summarise)
                      for p in picks])
        lo, hi = np.percentile(d, [2.5, 97.5])
        unk = [np.mean([str(res[s][q["video"]]["answers"].get(q["qid"], {}).get("answer", "")).strip().lower() in ("", "unknown")
                        for q in qs]) for s in SLUGS.values()]
        out[run] = (b - a, lo, hi)
        L.append(f"| {run} | {a:.1%} | {b:.1%} | {(b - a) * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {unk[0]:.0%} / {unk[1]:.0%} |")
    d, lo, hi = out[RUNS_E95[0]]
    L += ["", f"Rule (EXPERIMENTS.md {TAG.upper()}, fixed before): adopt for *now* if, on `{RUNS_E95[0]}`, E95 − reference ≥ +4 points "
          f"with the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f}). "
          + ", ".join(f"`{r}`" for r in RUNS_E95[1:]) + " reported."]
    Path(f"results/understanding/{TAG}_now.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
