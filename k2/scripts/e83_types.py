"""E83/E84: per question type, the paired video bootstrap of a memory difference (k2/EXPERIMENTS.md E83). CPU, no reads.

2,000 resamples of the 14 dev videos (seed 0), the same draws for both runs; "run@slug" as in e73_paired.py.
Writes results/understanding/{NAME}_types.md.
Usage: uv run python scripts/e83_types.py e83 e76_plain_step@qwen359bmlx4bits e76_plain@qwen359bmlx4bits
"""
import os
import sys
from pathlib import Path

import numpy as np

NAME, A_RUN, B_RUN = sys.argv[1:4]
sys.argv = [sys.argv[0]]
os.environ.pop("E73_PAIRS", None)
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e73_paired as E  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

KEYS = ("understanding", "now", "when_10s", "order", "presence", "error")


def score(qs, res, pick):
    rq, rr = [], {}
    for k, v in enumerate(pick):
        key = f"{v}#{k}"
        rr[key] = {"answers": {f"{key}|{q}": a for q, a in res[v]["answers"].items()},
                   "judged": {f"{key}|{q}": j for q, j in res[v]["judged"].items()}}
        rq += [{**q, "video": key, "qid": f"{key}|{q['qid']}"} for q in qs if q["video"] == v]
    out = summarise(rq, rr)
    return np.array([out[k] or 0.0 for k in KEYS])


def main():
    qs = questions("dev")
    vids = sorted({q["video"] for q in qs})
    A, B = E.load(A_RUN, vids), E.load(B_RUN, vids)
    picks = np.random.default_rng(0).choice(vids, (2000, len(vids)), replace=True)
    d = np.array([score(qs, A, p) - score(qs, B, p) for p in picks])
    full = score(qs, A, vids) - score(qs, B, vids)
    L = [f"# {NAME.upper()} — {A_RUN} − {B_RUN}, per question type", "",
         "2,000 resamples of the 14 dev videos (seed 0), the same draws for both runs.", "",
         "| Part | difference | 95 % interval | robust |", "|---|---|---|---|"]
    for k, f, col in zip(KEYS, full, d.T):
        lo, hi = np.percentile(col, [2.5, 97.5])
        L.append(f"| {k} | {f * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    Path(f"results/understanding/{NAME}_types.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
