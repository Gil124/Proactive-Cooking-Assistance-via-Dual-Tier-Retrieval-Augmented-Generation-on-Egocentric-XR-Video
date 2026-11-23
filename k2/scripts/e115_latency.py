"""E115: latency of K2 v4's looks on the 16 GB Mac (k2/EXPERIMENTS.md E115). No API.

The observer's 4B (Qwen3.5 4B MLX, thinking off) answers 20 error looks (E108's prompts and 6 frames of the live log's
segment; the first 20 questions the log covers) and 20 *when* looks (E114's prompt, 3 frames), one at a time, after one
warm-up call each. Frame decoding is excluded (frames are kept in memory by the live loop). Wall time per call and
mlx's peak memory. Writes results/understanding/e115_latency.md.
Usage: uv run python scripts/e115_latency.py
"""
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

os.environ["E107_ARM"] = "log"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e107_error_look as el  # noqa: E402
from k2_bench.understanding import questions  # noqa: E402


def main():
    import mlx.core as mx
    from k2_bench.models import load_model
    lw = el.log_windows()
    qs = [q for q in questions("dev") if q["type"] == "error" and el.window(q, lw)][:20]
    m = load_model("qwen35_4b_mlx4", "mps")
    times = {"error look (6 frames)": [], "when look (3 frames)": []}
    for v in dict.fromkeys(q["video"] for q in qs):
        vq = [q for q in qs if q["video"] == v]
        fr = el.frames(v, {el.window(q, lw) for q in vq})
        for q in vq:
            ims = fr[el.window(q, lw)]
            for name, imgs, text in (("error look (6 frames)", ims, el.prompt(q, len(ims))),
                                     ("when look (3 frames)", ims[::2], "These 3 frames, in time order, are from an egocentric cooking video. "
                                      f"Do these frames show the person doing this step: \"{el.step_of(q)}\"? Answer yes or no.")):
                p = m._template(m.processor, m.config, text, num_images=len(imgs), enable_thinking=False)
                t0 = time.perf_counter()
                m._generate(m.model, m.processor, p, image=imgs, max_tokens=16 if "error" in name else 8, temperature=0.0, verbose=False)
                times[name].append(time.perf_counter() - t0)
    for k in times:
        times[k] = times[k][1:]  # first call of each kind is the warm-up
    peak = mx.get_peak_memory() / 2**30
    L = ["# E115 — latency of K2 v4's looks on the 16 GB Mac (4B, MLX)", "",
         "One call at a time; frames already in memory; the first call of each kind dropped (warm-up).", "",
         "| Call | n | median s | 90th pct s |", "|---|---|---|---|"]
    L += [f"| {k} | {len(v)} | {np.median(v):.1f} | {np.percentile(v, 90):.1f} |" for k, v in times.items()]
    e = np.median(times["error look (6 frames)"])
    L += ["", f"mlx peak memory {peak:.1f} GB (the 4B only).", "",
          f"Rule (EXPERIMENTS.md E115, fixed before): the error look fits answering a question if its median is ≤ 10 s: {'met' if e <= 10 else 'not met'}."]
    Path("results/understanding/e115_latency.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
