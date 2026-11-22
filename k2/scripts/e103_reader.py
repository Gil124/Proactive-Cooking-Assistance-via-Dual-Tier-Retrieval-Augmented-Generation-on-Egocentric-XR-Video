"""E103: is the fine step log's gain (E100 stage B) specific to the 9B reader? (k2/EXPERIMENTS.md E103). CPU, no reads.

The 4B reader (Qwen3.5-4B MLX) read `e100_fine` and `e70_trig_step` as E93 (one question per call, then `when` with
never-unknown; caches `.Lqwen354bmlx4bits` / `…sw`). Objective parts without presence (mean of `when` ±10 s, order, error),
as E100's rule; the 4B's own `now` judgements are not used. Paired video bootstrap (10,000 resamples, seed 0). The 9B's
numbers (E100 stage B) beside them. Writes results/understanding/e103_reader.md.
Usage: uv run python scripts/e103_reader.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
READERS = {"4B": "Lqwen354bmlx4bit", "9B": "Lqwen359bmlx4bit"}
MEMS = ("e100_fine", "e70_trig_step")


def merged(run, v, slug):
    r = json.load(open(RUNS / run / M / f"{v}.understanding.{slug}s.json"))
    w = json.load(open(RUNS / run / M / f"{v}.understanding.{slug}sw.json"))
    return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}


def main():
    vids = sorted(json.loads((RUNS / "e70_trig_step" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["video"] in vids and q["type"] in ("when", "order", "error")]
    res = {(rd, m): {v: merged(m, v, s) for v in vids} for rd, s in READERS.items() for m in MEMS}

    def obj(key, pick):
        rq, rr = [], {}
        for k, v in enumerate(pick):
            kk = f"{v}#{k}"
            rr[kk] = {"answers": {f"{kk}|{q}": a for q, a in res[key][v]["answers"].items()}, "judged": {}}
            rq += [{**q, "video": kk, "qid": f"{kk}|{q['qid']}"} for q in qs if q["video"] == v]
        s = summarise(rq, rr)
        return float(np.mean([s["when_10s"] or 0, s["order"] or 0, s["error"] or 0])), s
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    L = ["# E103 — the fine step log's gain with the 4B reader (E100 stage B's memories)", "",
         f"{len(vids)} dev videos; objective parts without presence (when ±10 s, order, error); one question per call.", "",
         "| Reader | Memory | objective w/o presence | when_10s | order | error |", "|---|---|---|---|---|---|"]
    out = {}
    for rd in READERS:
        for m in MEMS:
            o, s = obj((rd, m), vids)
            L.append(f"| {rd} | {m} | {o:.1%} | {s['when_10s'] or 0:.1%} | {s['order'] or 0:.1%} | {s['error'] or 0:.1%} |")
        d = np.array([obj((rd, MEMS[0]), p)[0] - obj((rd, MEMS[1]), p)[0] for p in picks])
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[rd] = (obj((rd, MEMS[0]), vids)[0] - obj((rd, MEMS[1]), vids)[0], lo, hi)
    L += ["", "| Reader | fine − 7-phase | 95 % interval (videos resampled) |", "|---|---|---|"]
    L += [f"| {rd} | {d * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |" for rd, (d, lo, hi) in out.items()]
    d, lo, hi = out["4B"]
    L += ["", f"Rule (EXPERIMENTS.md E103, fixed before): the gain holds for the 4B reader if its fine − 7-phase on the objective "
          f"parts without presence is > 0 with the interval excluding 0: {'met' if d > 0 and lo > 0 else 'not met'}."]
    Path("results/understanding/e103_reader.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
