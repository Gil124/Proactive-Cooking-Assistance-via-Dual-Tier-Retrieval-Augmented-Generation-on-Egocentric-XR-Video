"""E188: where a look's time goes (k2/EXPERIMENTS.md E188). No API; Mac (MLX).

The 4B observer (K2 v3: food_any prompt with the item list) on 30 looks every 4 s from each of the first 3 E187 videos,
at 448 × 448 and 224 × 224. Per look, from mlx-vlm's stream stats: prompt tokens and reading time (image + text,
prompt_tokens / prompt_tps), answer tokens and writing time (generation_tokens / generation_tps), and the rest of the
wall time (image preprocessing, template, Python). Writes results/understanding/e188_look_profile.md.
Usage: uv run python scripts/e188_look_profile.py
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ["K2_OBSERVE"] = "food_any"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import SMALL  # noqa: E402

N_VIDEOS, N_LOOKS, EVERY = 3, 30, 4.0


def main():
    import cv2
    from mlx_vlm import stream_generate
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    obs = load_model("qwen35_4b_mlx4", "mps")
    stats = []

    def gen(model, processor, prompt, image, max_tokens, temperature, verbose):
        text, last = "", None
        for r in stream_generate(model, processor, prompt, image=image, max_tokens=max_tokens, temperature=temperature):
            text += r.text
            last = r
        stats.append(last)
        return text

    obs._generate = gen
    vids = json.load(open("data/e185/e187_videos.json"))[:N_VIDEOS]
    rows = []
    for size in (448, 224):
        for v in vids:
            obs.reset()
            for i, (t, f) in enumerate(sample_frames(SMALL / f"{v}.mp4", 1.0 / EVERY)):
                if i >= N_LOOKS:
                    break
                if size != 448:
                    f = cv2.resize(f, (size, size), interpolation=cv2.INTER_AREA)
                obs.t_now = t
                t0 = time.perf_counter()
                obs.observe(f)
                wall = time.perf_counter() - t0
                s = stats[-1]
                read, write = s.prompt_tokens / s.prompt_tps, s.generation_tokens / s.generation_tps
                rows.append({"size": size, "video": v, "t": t, "wall": wall, "prompt_tokens": s.prompt_tokens,
                             "read": read, "answer_tokens": s.generation_tokens, "write": write,
                             "rest": wall - read - write})
            print(size, v, "done", flush=True)
    Path("data/e185/e188_profile.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")

    lines = ["# E188: where a look's time goes (4B, HD-EPIC, every 4 s)", "",
             f"{N_VIDEOS} videos × {N_LOOKS} looks per image size. Medians; shares are of the median wall time.", "",
             "| Image | wall s | prompt tokens | reading s (share) | answer tokens | writing s (share) | rest s (share) |",
             "|---|---|---|---|---|---|---|"]
    for size in (448, 224):
        r = [x for x in rows if x["size"] == size]
        m = {k: float(np.median([x[k] for x in r])) for k in ("wall", "prompt_tokens", "read", "answer_tokens",
                                                              "write", "rest")}
        sh = lambda k: f"{m[k]:.2f} ({100 * m[k] / m['wall']:.0f} %)"  # noqa: E731
        lines.append(f"| {size} × {size} | {m['wall']:.2f} | {m['prompt_tokens']:.0f} | {sh('read')} | "
                     f"{m['answer_tokens']:.0f} | {sh('write')} | {sh('rest')} |")
    w = [x for x in rows if x["size"] == 448]
    share = float(np.median([x["write"] / x["wall"] for x in w]))
    lines += ["", "Rule (EXPERIMENTS.md E188, fixed before), 448 × 448: if writing the answer is ≥ 50 % of a look, the next "
              "speed test is a shorter answer; if reading is ≥ 50 %, caching the fixed text of the prompt; otherwise both.",
              f"- median writing share {100 * share:.0f} %: "
              + ("shorter answer" if share >= 0.5 else
                 "prompt caching" if float(np.median([x['read'] / x['wall'] for x in w])) >= 0.5 else "both")]
    Path("results/understanding/e188_look_profile.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
