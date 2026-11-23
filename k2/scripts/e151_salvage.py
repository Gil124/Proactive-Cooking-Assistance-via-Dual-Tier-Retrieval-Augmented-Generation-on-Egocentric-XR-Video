"""E151: the live reader's cut replies read for their choice (k2/EXPERIMENTS.md E151). CPU; no new calls. No API.

On E147's stored replies (data/runs/e143_live_reader_gen_all.json: 120-token limit) and E146's (…_all.json), where the
reply's JSON does not parse, `choice` and `answer` are taken by a regular expression. Scored as E146 against the batch
read (`.Lqwen354bmlx4bits` on `e100c_fine`); paired video bootstrap (10,000, seed 0). Writes results/understanding/e151_salvage.md.
Usage: uv run python scripts/e151_salvage.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def salvage(raw):
    got = {k: m[1] for k in ("choice", "answer") if (m := re.search(rf'"{k}"\s*:\s*"([^"]*)"', raw))}
    return got


def score(run):
    R = json.load(open(RUNS / f"{run}.json"))
    qs = [q for q in questions("dev") if q["video"] in R and q["qid"] in R[q["video"]]["answers"]]
    ok_l, ok_b, fixed = [], [], 0
    for q in qs:
        a = R[q["video"]]["answers"][q["qid"]]
        lv = a["answer"]
        if not lv:
            lv = {**salvage(a["raw"]), "qid": q["qid"]}
            fixed += len(lv) > 1
        b = json.load(open(RUNS / "e100c_fine" / M / f"{q['video']}.understanding.Lqwen354bmlx4bits.json"))["answers"].get(q["qid"]) or {}
        ok_l.append(score_one(q, lv, None) or 0)
        ok_b.append(score_one(q, b, None) or 0)
    vs = sorted({q["video"] for q in qs})
    per = {v: [(ok_l[i], ok_b[i]) for i, q in enumerate(qs) if q["video"] == v] for v in vs}
    picks = np.random.default_rng(0).choice(vs, (10000, len(vs)), replace=True)
    dd = np.array([np.mean([a - b for v in p for a, b in per[v]]) for p in picks])
    lo, hi = np.percentile(dd, [2.5, 97.5])
    return len(qs), fixed, np.mean(ok_l), np.mean(ok_b), lo, hi


def main():
    L = ["# E151 — the live reader's cut replies read for their choice", "",
         "Replies whose JSON does not parse are read for `choice` / `answer` by a regular expression. Objective.", "",
         "| Replies | questions | salvaged | live | batch | live − batch (95 % interval) |", "|---|---|---|---|---|---|"]
    out = {}
    for name, run in (("E147 (mlx-vlm decoding, 120 tokens)", "e143_live_reader_gen_all"), ("E146 (my loop, 120 tokens)", "e143_live_reader_all")):
        n, f, l, b, lo, hi = out[run] = score(run)
        L.append(f"| {name} | {n} | {f} | {l:.1%} | {b:.1%} | {(l - b) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}) |")
    n, f, l, b, lo, hi = out["e143_live_reader_gen_all"]
    L += ["", f"Rule (EXPERIMENTS.md E151, fixed before): on E147's replies, within ±3 points of the batch read: "
          f"{'met' if lo > -0.03 and hi < 0.03 else 'not met'}."]
    Path("results/understanding/e151_salvage.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
