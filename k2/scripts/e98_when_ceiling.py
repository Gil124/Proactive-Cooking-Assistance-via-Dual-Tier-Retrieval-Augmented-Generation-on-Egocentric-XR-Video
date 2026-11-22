"""E98: is *when* limited by the memory or by the reader? (k2/EXPERIMENTS.md E98). CPU, no reads.

Per *when* question (gold start t): does any memory line (as understanding.memory_text, any track) start within ±10 s
of t; per track too. Chance: share of 1 s grid points of the video with a line start within ±10 s. Reader: the reference
read's `when` answers (`.Lqwen359bmlx4bitsw`, E88 / E89 / E92 / E93). Writes results/understanding/e98_when_ceiling.md.
Usage: uv run python scripts/e98_when_ceiling.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS, M, TOL = Path("data/runs"), "qwen35_4b_mlx4", 10.0
MEMS = ("e70_trig_step", "e93_live", "e70_dense_step", "dev38_clean")


def starts(mem, tracks=None):
    return np.array(sorted(s["t_start"] for k, v in mem["tracks"].items() if k != "scene" and (tracks is None or k in tracks)
                           for s in v if s.get("text")))


def main():
    qs = [q for q in questions("dev") if q["type"] == "when"]
    vids = sorted({q["video"] for q in qs})
    L = ["# E98 — *when*: memory ceiling vs the reader", "",
         f"{len(qs)} *when* questions, {len(vids)} dev videos. Ceiling: a memory line starts within ±{TOL:.0f} s of the gold start.", "",
         "| Memory | ceiling: any line | step log only | notes only | chance (any line) | reader within 10 s | reader / ceiling | reader hits without a line near |",
         "|---|---|---|---|---|---|---|---|"]
    verdict = None
    for run in MEMS:
        hit, step, note, chance, rd, rd_out = [], [], [], [], [], 0
        for v in vids:
            mem = json.load(open(RUNS / run / M / f"{v}.memory.json"))
            a, s_, n_ = starts(mem), starts(mem, {"step"}), starts(mem, {"food", "action", "items"})
            end = max(x["t_end"] for t in mem["tracks"].values() for x in t) if a.size else 0
            grid = np.arange(0, end, 1.0)
            if a.size:
                chance.append(np.mean(np.min(np.abs(grid[:, None] - a[None, :]), 1) <= TOL))
            w = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bitsw.json"))["answers"]
            for q in (q for q in qs if q["video"] == v):
                near = lambda arr: bool(arr.size) and np.min(np.abs(arr - q["t"])) <= TOL
                h = near(a)
                hit.append(h); step.append(near(s_)); note.append(near(n_))
                ans = w.get(q["qid"]) or {}
                t = parse_mmss(ans.get("time")) or parse_mmss(ans.get("answer"))
                ok = t is not None and abs(t - q["t"]) <= TOL
                rd.append(ok)
                rd_out += ok and not h
        c, r = np.mean(hit), np.mean(rd)
        L.append(f"| {run} | {c:.1%} | {np.mean(step):.1%} | {np.mean(note):.1%} | {np.mean(chance):.1%} | {r:.1%} | "
                 f"{r / c:.0%} | {rd_out} |")
        if run == "e70_trig_step":
            verdict = (r / c, c, r)
    f, c, r = verdict
    L += ["", f"Rule (EXPERIMENTS.md E98, fixed before): on `e70_trig_step` the reader reaches {f:.0%} of the ceiling "
          f"({r:.1%} of {c:.1%}): P2 is {'reader-bound (< 50 %)' if f < 0.5 else 'memory-bound (≥ 50 %)'}."]
    Path("results/understanding/e98_when_ceiling.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
