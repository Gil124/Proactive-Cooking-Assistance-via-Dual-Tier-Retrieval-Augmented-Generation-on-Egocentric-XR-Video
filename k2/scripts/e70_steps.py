"""E70: the robust tracker's step log added to K2's memory (k2/EXPERIMENTS.md E70). Offline, no VLM calls.

Takes a run's memory (SRC: e66_trig or dev38_clean) and adds a track `step` = the online three-head tracker's K1 steps
(data/e44_post/e54_late3, E56b's online γ, FU9's DAG, lag 0; lovo heads, so a video's steps never saw its own labels).
Consecutive equal seconds are merged into segments; `other` seconds are not written. The reader sees lines like
"[01:05–01:40] STEP: cracking eggs" next to K2's notes. Writes data/runs/{OUT}/ for `k2 understand --run {OUT}`.
E74 (env E70_LAG=32): the lag-32 s tracker (E56b's lag-32 wide-grid γ) instead: a memory may revise the past 32 s.
E71 control (env E70_SHIFT=1): every step segment moved by half the video, wrapping round (same words, wrong times).
Usage: uv run python scripts/e70_steps.py e66_trig e70_trig_step
"""
import os
import json
import shutil
import sys

import numpy as np

SRC_RUN, OUT_RUN = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
import fu9_soft as F9  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
LABS = F9.STEPS + ["bg"]
OTHER = F9.LABELS.index("other")
LAG = int(os.environ.get("E70_LAG", "0"))  # E74
PHRASE = {"crack": "cracking eggs", "mix_eggs": "whisking / beating the eggs", "season": "adding salt or pepper",
          "heat_fat": "heating oil or butter in the pan", "eggs_into_pan": "pouring the eggs into the pan",
          "cook": "cooking / stirring the eggs in the pan", "plate": "putting the food on a plate / serving"}  # as e56_review.py


def steps(v, g):
    z = np.load(f"data/e44_post/e54_late3/{v}.npz")
    P = z["P"].copy()
    P[:, OTHER] *= g
    S, post = F9.track(P, F9.stay_fit([u for u in F9.DEV if u != v]), 1.0, LAG)
    lab = [LABS[i] for i in np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1).argmax(1)]
    t, segs = z["t"], []
    for k, x in enumerate(lab):
        if k and x == lab[k - 1]:
            continue
        end = next((j for j in range(k + 1, len(lab)) if lab[j] != x), len(lab))
        if x != "bg":
            segs.append({"t_start": float(t[k]), "t_end": float(t[end - 1] + 1.0), "text": PHRASE[x], "n": end - k})
    if os.environ.get("E70_SHIFT") == "1":  # E71: same segments, times moved by half the video (wrapping)
        T = float(t[-1] + 1.0)
        segs = sorted(({**s, "t_start": (s["t_start"] + T / 2) % T,
                        "t_end": min((s["t_start"] + T / 2) % T + s["t_end"] - s["t_start"], T)} for s in segs),
                      key=lambda s: s["t_start"])
    return segs


def main():
    F9.f3.P_START = F9.P_START_S
    g = json.load(open(f"results/fusion/e57_e56b_{'lag32_wide' if LAG else 'online'}_gamma.json"))["e54_late3"]
    src, out = RUNS / SRC_RUN, RUNS / OUT_RUN
    (out / M).mkdir(parents=True, exist_ok=True)
    meta = json.loads((src / "meta.json").read_text())
    n = 0
    for v in meta["videos"]:
        shutil.copy(src / M / f"{v}.jsonl", out / M / f"{v}.jsonl")
        mem = json.loads((src / M / f"{v}.memory.json").read_text())
        mem["tracks"]["step"] = steps(v, g[v])
        n += len(mem["tracks"]["step"])
        (out / M / f"{v}.memory.json").write_text(json.dumps(mem, indent=1))  # written after the jsonl: not rebuilt
    (out / "meta.json").write_text(json.dumps({**meta, "run_id": OUT_RUN, "e70_from": SRC_RUN,
                                               "e70_step_track": f"e54_late3 {'lag ' + str(LAG) + ' s' if LAG else 'online'}, E56b γ",
                                               "e71_shifted": os.environ.get("E70_SHIFT") == "1"}, indent=1))
    print(f"wrote {out}: {n} step segments")


if __name__ == "__main__":
    main()
