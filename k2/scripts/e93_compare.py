"""E93: the live prototype's memory on all 14 dev videos vs the offline simulation, leak-free protocol (k2/EXPERIMENTS.md E93).
CPU, no reads.

Answers as E92: one question per call (`.Lqwen359bmlx4bits`), `when` answers from E88's "never unknown" read
(`.Lqwen359bmlx4bitsw`). Live (`e93_live`) vs offline sparse + steps (`e70_trig_step`): pooled, per type, per video, and a
paired video bootstrap (10,000 resamples, seed 0, as E73). Live timing per video from results/e93_live_{v}.md (E75's four
from results/e75_live_{v}.md). Writes results/understanding/e93_compare.md.
Usage: uv run python scripts/e93_compare.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.understanding import questions, summarise  # noqa: E402
from e73_paired import score  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
E75 = ("22_30", "22_41", "22_37", "22_26")
ARMS = {"live prototype (E93)": "e93_live", "offline sparse + steps (E70)": "e70_trig_step"}
KEYS = ("understanding", "now", "when_10s", "order", "presence", "error")
N = 10000


def merged(run, v):
    r = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bits.json"))
    w = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bitsw.json"))
    return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}


def main():
    vids = json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"]
    qs = [q for q in questions("dev") if q["video"] in vids]
    res = {run: {v: merged(run, v) for v in vids} for run in ARMS.values()}
    L = ["# E93 — live prototype memory vs offline simulation, all 14 dev videos, leak-free protocol", "",
         f"{len(vids)} videos ({len(qs)} questions); 9B reader, one question per call, `when` with E88's \"never unknown\".", "",
         "| Memory | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    tot = {}
    for name, run in ARMS.items():
        s = summarise(qs, res[run])
        tot[run] = s["understanding"]
        L.append(f"| {name} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in KEYS) + " |")
    picks = np.random.default_rng(0).choice(vids, (N, len(vids)), replace=True)
    d = np.array([score(qs, res["e93_live"], p) - score(qs, res["e70_trig_step"], p) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    diff = tot["e93_live"] - tot["e70_trig_step"]
    L += ["", f"Live − offline: {diff * 100:+.1f} points, 95 % interval {lo * 100:+.1f} … {hi * 100:+.1f} "
          f"({N} paired resamples of the videos, seed 0).", "",
          "| Video | live | offline | difference | live timing (E68 rule) |", "|---|---|---|---|---|"]
    for v in vids:
        q1 = [q for q in qs if q["video"] == v]
        a, b = (summarise(q1, {v: res[r][v]})["understanding"] for r in ARMS.values())
        f = Path(f"results/{'e75' if v in E75 else 'e93'}_live_{v}.md")
        rule = next((x for x in f.read_text().splitlines() if x.startswith("Rule")), "") if f.exists() else ""
        L.append(f"| {v} | {a:.1%} | {b:.1%} | {(a - b) * 100:+.1f} | {'not met' if 'not met' in rule else 'met' if rule else '?'} |")
    ok = diff >= -0.08
    L += ["", f"Rule (EXPERIMENTS.md E93, fixed before): (i) live ≥ offline − 8 points pooled: {'met' if ok else 'not met'} "
          f"({diff * 100:+.1f}); (ii) robustly so if the interval's lower bound ≥ −8: {'yes' if lo >= -0.08 else 'no'} ({lo * 100:+.1f})."]
    Path("results/understanding/e93_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
