"""E182: observer models re-compared under the final K2 v3 setup (k2/EXPERIMENTS.md E182). No API.

Runs `e182_models` (qwen35_2b_mlx4, qwen3vl_8b_mlx4; food_any + anchor_names2 + claims, gate + cap, as dev38) against the
4B in `dev38_clean`. Per model: understanding by the local 9B reader, one question per call (`bits`), with a paired video
bootstrap against the 4B (2,000); per question type; median seconds per look. Writes results/understanding/e182_models.md.
Usage: uv run python scripts/e182_models.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

VIDS = ["22_30", "22_41", "22_37", "22_26", "22_31", "22_21", "22_137", "22_13", "22_2", "16_44", "16_10", "16_40", "16_17", "16_3"]
ARMS = {"Qwen3.5 4B (K2 v3, dev38_clean)": ("dev38_clean", "qwen35_4b_mlx4"),
        "Qwen3.5 2B": ("e182_models", "qwen35_2b_mlx4"), "Qwen3-VL 8B": ("e182_models", "qwen3vl_8b_mlx4")}
SUF = "understanding.Lqwen359bmlx4bits.json"


def main():
    allq = [q for q in questions("dev") if q["video"] in VIDS]
    res = {a: {v: json.loads((RUNS / r / m / f"{v}.{SUF}").read_text()) for v in VIDS} for a, (r, m) in ARMS.items()}
    ms = {a: np.median([x["ms"] for v in VIDS for x in map(json.loads, open(RUNS / r / m / f"{v}.jsonl")) if x.get("called") and x.get("ms")])
          for a, (r, m) in ARMS.items()}
    base = list(ARMS)[0]
    picks = np.random.default_rng(0).choice(VIDS, (2000, len(VIDS)), replace=True)

    def u(a, p):
        return summarise([q for q in allq if q["video"] in set(p)], {v: res[a][v] for v in set(p)})["understanding"]
    L = ["# E182 — observer models under the final K2 v3 setup", "", "14 dev videos; local 9B reader, one question per call. *Now* is model-judged.", "",
         "| Observer | understanding | now | when ±10 s | order | presence | error | s / look | − 4B (95 % interval) |", "|---|---|---|---|---|---|---|---|---|"]
    d = {}
    for a in ARMS:
        s = summarise(allq, res[a])
        if a != base:
            diff = [u(a, p) - u(base, p) for p in picks]
            d[a] = s["understanding"] - summarise(allq, res[base])["understanding"]
            ci = f"{d[a] * 100:+.1f} ({np.percentile(diff, 2.5) * 100:+.1f} … {np.percentile(diff, 97.5) * 100:+.1f})"
        else:
            ci = "–"
        L.append(f"| {a} | {s['understanding']:.1%} | {s['now']:.1%} | {s['when_10s']:.1%} | {s['order']:.1%} | {s['presence']:.1%} | "
                 f"{s['error']:.1%} | {ms[a] / 1000:.2f} | {ci} |")
    big, small = d["Qwen3-VL 8B"], d["Qwen3.5 2B"]
    L += ["", "Rule (EXPERIMENTS.md E182, fixed before): the 8B replaces the 4B if it scores ≥ 8 points higher "
          f"({big * 100:+.1f}: {'yes' if big >= 0.08 else 'no'}); the 2B replaces it if it scores no more than 3 points lower "
          f"({small * 100:+.1f}: {'yes' if small >= -0.03 else 'no'}). Otherwise the 4B stays."]
    Path("results/understanding/e182_models.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
