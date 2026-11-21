"""E73: paired video bootstrap of the memory differences in E65–E71 (k2/EXPERIMENTS.md E73). No API; CPU; no new reads.

The local 9B reader is deterministic (temperature 0; E72: a second pass is identical), so its noise across memories is
the videos'. For each pair of runs, the same 10,000 resamples of the 14 dev videos (seed 0) score both runs
(understanding.summarise on the cached per-video answers), giving a 95 % interval of the difference.
Writes results/understanding/e73_paired.md.
E78 (E73_PAIRS=e78): smaller readers on e76_plain_step ("run@slug" = that run read by another local model), scored on
the objective parts only (when ±10 s, order, presence, error; `now` is judged by the reader itself).
Usage: uv run python scripts/e73_paired.py   (E73_PAIRS=e74 / e76 / e77 / e78 / e79: those pairs -> {name}_paired.md)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import questions, summarise  # noqa: E402

M, F = "qwen35_4b_mlx4", "understanding.Lqwen359bmlx4bit.json"
PAIRS = [("e70_dense_step", "dev38_clean"), ("e70_dense_step", "e71_dense_shift"), ("e70_trig_step", "e66_trig"),
         ("e70_trig_step", "e71_trig_shift"), ("e70_trig_step", "dev38_clean"), ("e66_trig", "e65_s25"),
         ("e65_s25", "dev38_clean")]
if os.environ.get("E73_PAIRS") == "e74":  # E74: lag-32 s step log vs the online one
    PAIRS = [("e74_trig_lag", "e70_trig_step"), ("e74_dense_lag", "e70_dense_step"), ("e74_trig_lag", "dev38_clean")]
if os.environ.get("E73_PAIRS") == "e76":  # E76: observer told the tracker's step
    PAIRS = [("e76_hint_step", "e76_plain_step"), ("e76_plain_step", "e70_trig_step"), ("e76_hint", "e76_plain")]
if os.environ.get("E73_PAIRS") == "e77":  # E77: which K2 tracks matter beside the step log
    PAIRS = [("e76_plain_step", "e77_step"), ("e76_plain_step", "e77_step_action"), ("e76_plain_step", "e77_step_food_items")]
OBJ = os.environ.get("E73_PAIRS") == "e78" or os.environ.get("E73_OBJ") == "1"  # E80: E73_OBJ=1 -> {name}_obj_paired.md
if OBJ:  # E78: 4B and 2B readers vs the 9B on the same memory
    PAIRS = [("e76_plain_step@qwen354bmlx4bit", "e76_plain_step"), ("e76_plain_step@qwen352b4bit", "e76_plain_step"),
             ("e76_plain@qwen354bmlx4bit", "e76_plain")]
if os.environ.get("E73_PAIRS") == "e79":  # E79: smaller readers' `now` judged by the 9B (full score)
    PAIRS = [("e76_plain_step@qwen354bmlx4bitj9", "e76_plain_step"), ("e76_plain_step@qwen352b4bitj9", "e76_plain_step"),
             ("e76_plain@qwen354bmlx4bitj9", "e76_plain"), ("e76_plain_step@qwen359bmlx4bitj9", "e76_plain_step")]
if os.environ.get("E73_PAIRS") == "e80":  # E80: the 4B reader with thinking on (its `now` judged by the 9B)
    PAIRS = [("e76_plain_step@qwen354bmlx4bittj9", "e76_plain_step@qwen354bmlx4bitj9"),
             ("e76_plain_step@qwen354bmlx4bittj9", "e76_plain_step")]
if os.environ.get("E73_PAIRS") == "e81":  # E81: one question per reader call vs all of a video's at once (9B)
    PAIRS = [("e76_plain_step@qwen359bmlx4bits", "e76_plain_step")]
if os.environ.get("E73_PAIRS") == "e82":  # E82: one call per question type vs one per question; step-log gain by type
    PAIRS = [("e76_plain_step@qwen359bmlx4bity", "e76_plain_step@qwen359bmlx4bits"),
             ("e76_plain_step@qwen359bmlx4bity", "e76_plain_step"),
             ("e76_plain_step@qwen359bmlx4bity", "e76_plain@qwen359bmlx4bity")]
if os.environ.get("E73_PAIRS") == "e83":  # E83: the step-log gain with one question per call (no leak)
    PAIRS = [("e76_plain_step@qwen359bmlx4bits", "e76_plain@qwen359bmlx4bits"),
             ("e76_plain_step", "e76_plain")]
if os.environ.get("E73_PAIRS") == "e84":  # E84: dense memory's step-log gain with one question per call
    PAIRS = [("e70_dense_step@qwen359bmlx4bits", "dev38_clean@qwen359bmlx4bits"), ("e70_dense_step", "dev38_clean"),
             ("dev38_clean@qwen359bmlx4bits", "dev38_clean")]
if os.environ.get("E73_PAIRS") == "e85":  # E85: dual-tier retrieval read vs the full log, one question per call
    PAIRS = [("e70_dense_step@qwen359bmlx4bitsr", "e70_dense_step@qwen359bmlx4bits"),
             ("dev38_clean@qwen359bmlx4bitsr", "dev38_clean@qwen359bmlx4bits"),
             ("e70_dense_step@qwen359bmlx4bitsr", "dev38_clean@qwen359bmlx4bitsr")]
if os.environ.get("E73_PAIRS") == "e86":  # E86: the 4B observer model as the dual-tier question reader
    PAIRS = [("e70_dense_step@qwen354bmlx4bitsr", "e70_dense_step@qwen359bmlx4bitsr"),
             ("e70_dense_step@qwen354bmlx4bitsr", "e70_dense_step@qwen359bmlx4bits")]
if os.environ.get("E73_PAIRS") == "e87":  # E87: dual-tier read with the content tier by MiniLM similarity
    PAIRS = [("e70_dense_step@qwen359bmlx4bitsre", "e70_dense_step@qwen359bmlx4bits"),
             ("e70_dense_step@qwen359bmlx4bitsre", "e70_dense_step@qwen359bmlx4bitsr")]
N = 10000


def load(run, vids):
    run, _, slug = run.partition("@")
    f = f"understanding.L{slug}.json" if slug else F
    return {v: json.load(open(f"data/runs/{run}/{M}/{v}.{f}")) for v in vids}


def score(qs, res, pick):
    rq, rr = [], {}
    for k, v in enumerate(pick):
        key = f"{v}#{k}"
        rr[key] = {"answers": {f"{key}|{q}": a for q, a in res[v]["answers"].items()},
                   "judged": {f"{key}|{q}": j for q, j in res[v]["judged"].items()}}
        rq += [{**q, "video": key, "qid": f"{key}|{q['qid']}"} for q in qs if q["video"] == v]
    out = summarise(rq, rr)
    if OBJ:
        return float(np.mean([out[k] for k in ("when_10s", "order", "presence", "error")]))
    return out["understanding"]


def main():
    qs = questions("dev")
    vids = sorted({q["video"] for q in qs})
    runs = {r for p in PAIRS for r in p}
    res = {r: load(r, vids) for r in runs}
    picks = np.random.default_rng(0).choice(vids, (N, len(vids)), replace=True)
    cache = {r: np.array([score(qs, res[r], p) for p in picks]) for r in runs}
    full = {r: score(qs, res[r], vids) for r in runs}
    L = ["# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)", "",
         f"{N} resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair." + (" Score: objective parts only (mean of when ±10 s, order, presence bal., error bal.)." if OBJ else ""), "",
         "| A − B | A | B | difference | 95 % interval | robust (excludes 0) |", "|---|---|---|---|---|---|"]
    for a, b in PAIRS:
        d = cache[a] - cache[b]
        lo, hi = np.percentile(d, [2.5, 97.5])
        L.append(f"| {a} − {b} | {full[a]:.1%} | {full[b]:.1%} | {(full[a] - full[b]) * 100:+.1f} | "
                 f"{lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    L += ["", "Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83 / E84 / E85 / E86 / E87, fixed before): a difference is robust if its 95 % interval excludes 0."]
    Path(f"results/understanding/{os.environ.get('E73_PAIRS') or 'e73'}{'_obj' if os.environ.get('E73_OBJ') == '1' else ''}_paired.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
