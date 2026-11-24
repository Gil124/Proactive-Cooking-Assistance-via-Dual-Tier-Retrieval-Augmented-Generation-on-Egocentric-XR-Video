"""E169: E162b's longest-segment *order* rule (both-logged questions only) on four step logs (k2/EXPERIMENTS.md E169).
CPU; no new calls. No API.

Logs from e100_fine_steps.fine_logs() (heads trained leave-one-video-out): three heads (SigLIP 2, DINOv2, Qwen3-VL-
Embedding) causal = the live log (E100c), three heads centred, SigLIP 2 alone causal, SigLIP 2 alone centred. An *order*
question both of whose steps the log has is answered by the order of their longest segments' starts; the rest keep the
9B reader on `e100c_fine`. Accuracy over all 112; paired video bootstrap (10,000, seed 0) against the reader.
Writes results/understanding/e169_order_logs.md.
Usage: uv run python scripts/e169_order_logs.py
"""
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e100_fine_steps as fs  # noqa: E402
from e93_compare import merged  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

LOGS = {"three heads, causal (live, E100c)": (["siglip2_so400m", "dinov2_l14", "qwen3vl_emb2b"], True),
        "three heads, centred": (["siglip2_so400m", "dinov2_l14", "qwen3vl_emb2b"], False),
        "SigLIP 2 alone, causal": (["siglip2_so400m"], True),
        "SigLIP 2 alone, centred": (["siglip2_so400m"], False)}


def main():
    DEV = fs.DEV
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    rd = {v: merged("e100c_fine", v) for v in DEV}
    reader = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]) or {}, None) or 0 for q in qs}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L = ["# E169 — the longest-segment *order* rule (both-logged questions) on four step logs", "",
         f"{len(qs)} *order* questions, {len(DEV)} dev videos; questions both of whose steps the log has are answered by their longest "
         "segments' order, the rest by the 9B reader. Objective.", "",
         "| Step log | both-logged questions | order accuracy | rule − reader (95 % interval) |", "|---|---|---|---|"]
    out = {}
    for name, (encs, causal) in LOGS.items():
        fs.ENCS, fs.CAUSAL = encs, causal
        logs, _ = fs.fine_logs()
        longest = {}
        for v in DEV:
            for s in logs[v]:
                k = (v, s["text"])
                if k not in longest or s["t_end"] - s["t_start"] > longest[k][1]:
                    longest[k] = (s["t_start"], s["t_end"] - s["t_start"])
        ok, n = {}, 0
        for q in qs:
            x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
            a, b = longest.get((q["video"], x)), longest.get((q["video"], y))
            ok[q["qid"]] = reader[q["qid"]]
            if a and b and a[0] != b[0]:
                c = "A" if a[0] < b[0] else "B"
                ok[q["qid"]] = score_one(q, {"answer": c, "choice": c}, None) or 0
                n += 1
        per = {v: [ok[q["qid"]] - reader[q["qid"]] for q in qs if q["video"] == v] for v in DEV}
        lo, hi = np.percentile([np.mean([x for v in p for x in per[v]]) for p in picks], [2.5, 97.5])
        d = np.mean(list(ok.values())) - np.mean(list(reader.values()))
        out[name] = (d, lo)
        L.append(f"| {name} | {n} | {np.mean(list(ok.values())):.1%} | {d * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}) |")
    L.append(f"| 9B reader (all questions) | – | {np.mean(list(reader.values())):.1%} | – |")
    others = [k for k in LOGS if "live" not in k]
    ok3 = all(out[k][0] >= 0.04 and out[k][1] > 0 for k in others)
    L += ["", f"Rule (EXPERIMENTS.md E169, fixed before): not one log's artefact if, on each of the three other logs, rule − reader ≥ +4 points "
          f"with the interval excluding 0: {'met' if ok3 else 'not met'} ({', '.join(f'{out[k][0] * 100:+.1f}' for k in others)})."]
    Path("results/understanding/e169_order_logs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
