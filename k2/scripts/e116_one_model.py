"""E116: K2 v4 on one model — the 4B reads too (k2/EXPERIMENTS.md E116). CPU; no new calls. No API.

E110's K2 v4 (*now* / *when* by rule from the live fine log, *error* by the 4B's look, order / presence by the 9B
reader) against the same with the 4B reader (E105's caches on `e100c_fine`) for order, presence, the *when* fallback
and the *error* fallback. The *now* rule answers keep their 9B judgements (the judge is the evaluation, not the
system). Understanding and the objective parts without presence; paired video bootstrap (10,000, seed 0).
Writes results/understanding/e116_one_model.md.
Usage: uv run python scripts/e116_one_model.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e106_v4 as m6  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def merged4(run, v):
    r = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen354bmlx4bits.json"))
    w = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen354bmlx4bitsw.json"))
    return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}


def with_look(base, qs):
    look = json.loads((RUNS / "e107_error_look_log.json").read_text())
    out = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in base.items()}
    for q in qs:
        if q["type"] == "error" and not look[q["qid"]].get("fallback"):
            out[q["video"]]["answers"][q["qid"]] = {"answer": look[q["qid"]]["answer"]}
    return out


def main():
    DEV = m6.DEV
    qs = [q for q in questions("dev") if q["video"] in DEV]
    nine = with_look(m6.v4(), qs)
    m6.merged = merged4
    four = with_look(m6.v4(), qs)
    res = {"K2 v4, one model (4B)": four, "K2 v4 (E110, 9B reader)": nine}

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
    L = ["# E116 — K2 v4 on one model: the 4B also reads", "",
         f"{len(DEV)} dev videos ({len(qs)} questions); *now* by rule, judged by the 9B (model-judged); the rest objective.", "",
         "| System | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    a, b = list(res)
    L += ["", "| 4B − 9B | difference | 95 % interval (videos resampled) |", "|---|---|---|"]
    out = {}
    for obj in (False, True):
        d = np.array([sc(a, p, obj) - sc(b, p, obj) for p in picks])
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[obj] = (sc(a, DEV, obj) - sc(b, DEV, obj), lo, hi)
        L.append(f"| {'objective w/o presence' if obj else 'understanding'} | {out[obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out[False]
    L += ["", f"Rule (EXPERIMENTS.md E116, fixed before): K2 v4 can run on one model (the 4B) if the interval's lower end of 4B − 9B on "
          f"understanding is above −3 points: {'met' if lo > -0.03 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e116_one_model.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
