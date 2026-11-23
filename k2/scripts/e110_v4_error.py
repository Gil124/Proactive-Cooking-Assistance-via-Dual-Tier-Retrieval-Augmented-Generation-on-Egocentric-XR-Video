"""E110: K2 v4 candidate plus the error check by looking (k2/EXPERIMENTS.md E110). CPU; no new calls. No API.

As E106's v4 (`scripts/e106_v4.py`: *now* and *when* by rule from the fine log, the 9B reader for the rest), but the
*error* answers are E108's (the 4B VLM on 6 frames of the live log's first segment of the asked step; the reader's
answer where the log lacks the step). Only the error answers change. Against v4 (primary) and K2 v3 live (`e93_live`);
understanding and the objective parts without presence; paired video bootstrap (10,000, seed 0).
Writes results/understanding/e110_v4_error.md.
Usage: uv run python scripts/e110_v4_error.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, merged, v4  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402


def main():
    qs = [q for q in questions("dev") if q["video"] in DEV]
    look = json.loads(Path("data/runs/e107_error_look_log.json").read_text())
    base = v4()
    err = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in base.items()}
    for q in qs:
        if q["type"] == "error" and not look[q["qid"]].get("fallback"):
            err[q["video"]]["answers"][q["qid"]] = {"answer": look[q["qid"]]["answer"]}
    res = {"v4 + error look": err, "v4": base, "e93_live": {v: merged("e93_live", v) for v in DEV}}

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
    L = ["# E110 — K2 v4 candidate plus the error check by looking (E108's answers)", "",
         f"{len(DEV)} dev videos ({len(qs)} questions); *now* judged by the 9B (model-judged), the rest objective.", "",
         "| Answers | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) |", "|---|---|---|---|"]
    out = {}
    for b in ("v4", "e93_live"):
        for obj in (False, True):
            d = np.array([sc("v4 + error look", p, obj) - sc(b, p, obj) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            out[b, obj] = (sc("v4 + error look", DEV, obj) - sc(b, DEV, obj), lo, hi)
            L.append(f"| v4 + error look − {b} | {'objective w/o presence' if obj else 'understanding'} | {out[b, obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out["v4", False]
    L += ["", f"Rule (EXPERIMENTS.md E110, fixed before): add the error check to K2 v4 if (v4 + error look) − v4 on understanding is > 0 with "
          f"the interval excluding 0: {'met' if d > 0 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e110_v4_error.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
