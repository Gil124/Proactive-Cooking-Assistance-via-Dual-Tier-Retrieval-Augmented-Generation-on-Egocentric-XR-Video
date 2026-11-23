"""E122: is K2 v4's reader robust to its instructions' wording? (k2/EXPERIMENTS.md E122). CPU; no API.

The 4B reader read `e100c_fine` again with reworded instructions (K2_PARA=1; caches `.Lqwen354bmlx4bitsq` / `…swq`).
K2 v4 on one model (E116: *now* / *when* by rule, *error* by the look, order / presence and fallbacks by the 4B reader)
with the reworded reader against the original. Also the reader alone (order, presence, error, *when* ±10 s).
Paired video bootstrap (10,000, seed 0). Writes results/understanding/e122_reader_wording.md.
Usage: uv run python scripts/e122_reader_wording.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e106_v4 as m6  # noqa: E402
from e116_one_model import with_look  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def merged_as(suffix):
    def f(run, v):
        r = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen354bmlx4bits{suffix}.json"))
        w = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen354bmlx4bitsw{suffix}.json"))
        return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}
    return f


def main():
    DEV = m6.DEV
    qs = [q for q in questions("dev") if q["video"] in DEV]
    res = {}
    for name, suf in (("reworded", "q"), ("original", "")):
        m6.merged = merged_as(suf)
        res[f"K2 v4, 4B, {name}"] = with_look(m6.v4(), qs)
        res[f"reader alone, 4B, {name}"] = {v: m6.merged("e100c_fine", v) for v in DEV}

    def sc(r, pick, obj):
        rq, rr = [], {}
        for k, v in enumerate(pick):
            kk = f"{v}#{k}"
            rr[kk] = {"answers": {f"{kk}|{q}": a for q, a in res[r][v]["answers"].items()},
                      "judged": {f"{kk}|{q}": j for q, j in res[r][v]["judged"].items()}}
            rq += [{**q, "video": kk, "qid": f"{kk}|{q['qid']}"} for q in qs if q["video"] == v]
        s = summarise(rq, rr)
        return float(np.mean([s["when_10s"] or 0, s["order"] or 0, s["error"] or 0])) if obj else s["understanding"]
    keys = ("understanding", "now", "when_10s", "order", "presence", "error")
    L = ["# E122 — K2 v4's reader under reworded instructions (4B, live fine memory)", "",
         f"{len(DEV)} dev videos ({len(qs)} questions); *now* in K2 v4 by rule (9B-judged); the reader alone's *now* is its own judge's. "
         "The rest objective.", "", "| System | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L += ["", "| Reworded − original | measure | difference | 95 % interval (videos resampled) |", "|---|---|---|---|"]
    out = {}
    for sysn in ("K2 v4, 4B", "reader alone, 4B"):
        a, b = f"{sysn}, reworded", f"{sysn}, original"
        for obj in (False, True):
            d = np.array([sc(a, p, obj) - sc(b, p, obj) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            out[sysn, obj] = (sc(a, DEV, obj) - sc(b, DEV, obj), lo, hi)
            L.append(f"| {sysn} | {'objective w/o presence' if obj else 'understanding'} | {out[sysn, obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out["K2 v4, 4B", False]
    L += ["", f"Rule (EXPERIMENTS.md E122, fixed before): K2 v4 is robust to the reader's wording if the interval of reworded − original on "
          f"understanding lies within ±3 points: {'met' if lo > -0.03 and hi < 0.03 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e122_reader_wording.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
