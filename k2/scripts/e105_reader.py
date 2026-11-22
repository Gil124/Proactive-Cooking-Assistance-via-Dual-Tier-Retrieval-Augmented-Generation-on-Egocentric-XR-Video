"""E105: can the live prototype with the fine step log use the 4B reader? (k2/EXPERIMENTS.md E105). CPU, no reads.

The 4B reader (Qwen3.5-4B MLX) read `e100c_fine` and `e93_live` (the live prototype's memories with and without the fine
log, E100c) as E93 (one question per call, then `when` with never-unknown; caches `.Lqwen354bmlx4bits` / `…sw`). Objective
parts without presence (mean of `when` ±10 s, order, error), as E100c's rule; the 4B's own `now` judgements are not used.
Paired video bootstrap (10,000 resamples, seed 0). The 9B's numbers (E100c) beside them, and 4B − 9B on `e100c_fine`.
Writes results/understanding/e105_reader.md.
Usage: uv run python scripts/e105_reader.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
READERS = {"4B": "Lqwen354bmlx4bit", "9B": "Lqwen359bmlx4bit"}
MEMS = ("e100c_fine", "e93_live")


def merged(run, v, slug):
    r = json.load(open(RUNS / run / M / f"{v}.understanding.{slug}s.json"))
    w = json.load(open(RUNS / run / M / f"{v}.understanding.{slug}sw.json"))
    return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}


def main():
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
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
    L = ["# E105 — the live prototype's memories (fine log vs 7-phase) with the 4B reader", "",
         f"{len(vids)} dev videos; objective parts without presence (when ±10 s, order, error); one question per call.", "",
         "| Reader | Memory | objective w/o presence | when_10s | order | error |", "|---|---|---|---|---|---|"]
    for rd in READERS:
        for m in MEMS:
            o, s = obj((rd, m), vids)
            L.append(f"| {rd} | {m} | {o:.1%} | {s['when_10s'] or 0:.1%} | {s['order'] or 0:.1%} | {s['error'] or 0:.1%} |")
    out = {}
    for name, a, b in (("4B: fine − 7-phase", ("4B", MEMS[0]), ("4B", MEMS[1])),
                       ("9B: fine − 7-phase", ("9B", MEMS[0]), ("9B", MEMS[1])),
                       ("fine log: 4B − 9B", ("4B", MEMS[0]), ("9B", MEMS[0]))):
        d = np.array([obj(a, p)[0] - obj(b, p)[0] for p in picks])
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[name] = (obj(a, vids)[0] - obj(b, vids)[0], lo, hi)
    L += ["", "| Comparison | difference | 95 % interval (videos resampled) |", "|---|---|---|"]
    L += [f"| {n} | {d * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |" for n, (d, lo, hi) in out.items()]
    d, lo, hi = out["4B: fine − 7-phase"]
    L += ["", f"Rule (EXPERIMENTS.md E105, fixed before): the live prototype's fine-log gain holds for the 4B reader if its "
          f"fine − 7-phase on the objective parts without presence is > 0 with the interval excluding 0: "
          f"{'met' if d > 0 and lo > 0 else 'not met'}. Reported, no rule: fine log 4B − 9B (the cost of the smaller reader)."]
    Path("results/understanding/e105_reader.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
