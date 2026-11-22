"""E106: K2 v4 candidate — the live prototype's memory with the fine step log, *now* and *when* answered by rule from the
log, the rest by the reader (k2/EXPERIMENTS.md E106). CPU; no new reads or judgements. No API.

v4 answers, per question on the 14 dev videos (live memory `e100c_fine`, E100c):
  now:  E102's rule answer and its 9B judgement (data/runs/e102_now_rule.json);
  when: the first fine segment of the asked step (E100c's log), else the 9B reader's never-unknown answer on `e100c_fine`;
  order, presence, error: the 9B reader on `e100c_fine` (one question per call), unchanged.
Compared with the reader alone on `e100c_fine` (primary) and on `e93_live` (K2 v3 live). Understanding and the objective
parts without presence; paired video bootstrap (10,000 resamples, seed 0). Writes results/understanding/e106_v4.md.
Usage: uv run python scripts/e106_v4.py
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e100_fine_steps import DEV, fine_logs  # noqa: E402
from e93_compare import merged  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS = Path("data/runs")


def v4():
    logs, _ = fine_logs()
    rule = json.loads((RUNS / "e102_now_rule.json").read_text())
    out = {}
    for v in DEV:
        r = merged("e100c_fine", v)
        ans, jud = dict(r["answers"]), dict(r["judged"])
        for q in questions("dev"):
            if q["video"] != v:
                continue
            if q["type"] == "now":
                ans[q["qid"]], jud[q["qid"]] = rule["answers"][v][q["qid"]], rule["judged"][v].get(q["qid"], {})
            elif q["type"] == "when":
                step = re.search(r'"(.+)"', q["question"])[1]
                segs = [s for s in logs[v] if s["text"] == step]
                if segs:
                    t = int(segs[0]["t_start"])
                    ans[q["qid"]] = {"time": f"{t // 60}:{t % 60:02d}", "answer": "rule"}
        out[v] = {"answers": ans, "judged": jud}
    return out


def main():
    qs = [q for q in questions("dev") if q["video"] in DEV]
    res = {"v4": v4(), "e100c_fine": {v: merged("e100c_fine", v) for v in DEV}, "e93_live": {v: merged("e93_live", v) for v in DEV}}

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
    L = ["# E106 — K2 v4 candidate: live memory with the fine log; *now* and *when* by rule, the rest by the reader", "",
         f"{len(DEV)} dev videos ({len(qs)} questions); 9B reader, one question per call; *now* judged by the 9B (model-judged), "
         "the rest objective. Presence decoys are other recipes' steps (a recipe-specific log rejects them).", "",
         "| Answers | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) |", "|---|---|---|---|"]
    out = {}
    for b in ("e100c_fine", "e93_live"):
        for obj in (False, True):
            d = np.array([sc("v4", p, obj) - sc(b, p, obj) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            out[b, obj] = (sc("v4", DEV, obj) - sc(b, DEV, obj), lo, hi)
            L.append(f"| v4 − {b} | {'objective w/o presence' if obj else 'understanding'} | {out[b, obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out["e100c_fine", False]
    L += ["", f"Rule (EXPERIMENTS.md E106, fixed before): adopt v4's answering as K2 v4 if v4 − reader on `e100c_fine` on understanding "
          f"is > 0 with the interval excluding 0: {'met' if d > 0 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e106_v4.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
