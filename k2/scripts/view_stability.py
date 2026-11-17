"""
View stability around key moments (EXPERIMENTS.md, E03). SSIM between consecutive frames as a
proxy for head stability: median around gold step starts and per step type, dev split.
Reads cached gate signals; writes results/analysis/view_stability_{split}.md.

    uv run python scripts/view_stability.py [split] [fps]
"""

import glob
import json
import sys

import numpy as np

from k2_bench import segments
from k2_bench.paths import CACHE, RESULTS, load_config

split = sys.argv[1] if len(sys.argv) > 1 else "dev"
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
vids = load_config("splits")["captaincook4d"][split]
all_s, around, by_step = [], [], {}
for v in vids:
    d = json.load(open(glob.glob(str(CACHE / "gate" / f"{v}_{fps:g}fps_all_*.json"))[0]))
    t, s = np.array(d["t"]), np.array(d["ssim"], dtype=float)
    s[0] = np.nan
    all_s += list(s[1:])
    for seg in segments.load()[v]:
        a, b = seg["t_start"], seg["t_end"]
        win = [s[(t >= a + lo) & (t < a + hi)] for lo, hi in ((-6, -2), (-1, 1), (2, 6))]
        if all(len(w) for w in win):
            around.append([np.nanmean(w) for w in win])
        inside = s[(t >= a) & (t < b)]
        by_step.setdefault(seg["label"], []).extend(inside[~np.isnan(inside)])
a = np.array(around)
lines = [f"# View stability on {split} ({len(vids)} videos, {fps:g} fps)", "",
         "Consecutive-frame SSIM (higher = steadier view).", "",
         f"- All frames: median {np.median(all_s):.2f}",
         f"- Around gold step starts (n={len(a)}): 2–6 s before {np.median(a[:, 0]):.2f}, "
         f"at the start ±1 s {np.median(a[:, 1]):.2f}, 2–6 s after {np.median(a[:, 2]):.2f}", "",
         "| During step | Median SSIM | Frames with SSIM ≥ 0.8 | Frames |", "|---|---|---|---|"]
for k, v in sorted(by_step.items(), key=lambda kv: -np.median(kv[1])):
    v = np.array(v)
    lines.append(f"| {k} | {np.median(v):.2f} | {np.mean(v >= 0.8):.0%} | {len(v)} |")
out = RESULTS / "analysis" / f"view_stability_{split}.md"
out.write_text("\n".join(lines) + "\n")
print(out.read_text())
