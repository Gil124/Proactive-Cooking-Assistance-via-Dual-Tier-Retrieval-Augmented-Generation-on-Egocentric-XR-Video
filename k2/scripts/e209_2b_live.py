"""E209: the 2B observer in K2's newest form, live, against the 4B (k2/EXPERIMENTS.md E209). GPU, then CPU scoring.

The author (2026-12-04): compare the 2B in the end version of K2, to see whether it keeps the results with less
computing. E185 (old prompt): the 2B looks in 1.24 s against 2.34 s but scores −0.018 / −0.012 above chance. Here the
2B gets E207's form: live whenever free, two frames at 320 1 s apart, E204's motion-verb definitions, the instructions
reused (cached2), no minimum. Compute is compared through the share of time the GPU is busy (look time ÷ spacing): runs
are thinned to a longest-first rule (keep a look when ≥ G s have passed since the last kept one).
`look V [MODEL]` → data/e185/e209_live_2b/V.jsonl; `score` → results/understanding/e209_2b_live.md.
"""
import json
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, videos  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402
from e207_live_defs import FPS, camera  # noqa: E402

RUNS = {"qwen35_2b_mlx4": "e209_live_2b", "qwen35_4b_mlx4": "e207_live_defs"}


def look(v, model="qwen35_2b_mlx4", seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUNS[model] if seconds is None else RUNS[model] + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    _, f0 = next(iter(sample_frames(SMALL / f"{v}.mp4", FPS)))
    f0 = cv2.resize(f0, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
    obs = load_model(model, "mps")
    obs.prompt = DEFS
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    ask.before = f0
    obs.observe(f0)  # warm-up and prefix snapshot, before the clock starts
    obs.reset()
    done, rows, ring = threading.Event(), [], []
    t0 = time.perf_counter()
    th = threading.Thread(target=camera, args=(v, t0, ring, done), daemon=True)
    th.start()
    while not ring:
        time.sleep(0.01)
    while not done.is_set() and (seconds is None or time.perf_counter() - t0 < seconds):
        snap = list(ring)
        k, t, f = snap[-1]  # the newest frame, and the one 1 s before it (or the oldest kept)
        ask.before = snap[0][2]
        obs.t_now = t
        s = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - s) * 1000, "lag": s - t0 - k / FPS,
                     "dt": t - snap[0][1], "text": getattr(o, "text", {})})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, model, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def thin(rows, G):
    keep = []
    for r in rows:
        if not keep or r["t"] - keep[-1]["t"] >= G:
            keep.append(r)
    return keep


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    R = {m: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V} for m, d in RUNS.items()}
    look_s = {m: np.median([r["ms"] for v in V for r in R[m][v]]) / 1000 for m in R}
    two, four = "qwen35_2b_mlx4", "qwen35_4b_mlx4"
    # equal compute: the 2B's spacing that gives the GPU share of the 4B every 4 s
    g_eq = round(4.0 * look_s[two] / look_s[four], 1)
    arms = {"4B whenever free (E207)": (four, 0), "2B whenever free": (two, 0), "4B every 4 s": (four, 4.0),
            f"2B every {g_eq:g} s (same GPU share as 4B every 4 s)": (two, g_eq), "2B every 4 s": (two, 4.0),
            "4B every 8 s": (four, 8.0)}
    rng = np.random.default_rng(0)
    L = ["# E209: the 2B observer in K2's newest form, live, against the 4B (39 dev videos; objective)", "",
         f"Median look: 4B {look_s[four]:.2f} s, 2B {look_s[two]:.2f} s. GPU share = look time ÷ median spacing between looks.", "",
         "| Arm | looks / video | GPU share | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|---|"]
    ex = {}
    for name, (m, G) in arms.items():
        rows = {v: thin(R[m][v], G) if G else R[m][v] for v in V}
        E = {v: entries(rows[v], {r["t"] for r in rows[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[m][v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        gap = np.median(np.concatenate([np.diff([r["t"] for r in rows[v]]) for v in V]))
        L.append(f"| {name} | {np.mean([len(rows[v]) for v in V]):.0f} | {min(1.0, look_s[m] / gap):.0%} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    names = list(arms)
    L += ["", "Per-video differences of F1 above chance (2B − 4B):"]
    lo = {}
    for a, b in ((names[1], names[0]), (names[3], names[2]), (names[4], names[2])):
        for tau in (1, 3):
            d = [ex[(a, tau)][v] - ex[(b, tau)][v] for v in V]
            l, h = boot(d)
            lo[(a, tau)] = l
            L.append(f"- {a} − {b}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    lag = np.median([r["lag"] for v in V for r in R[two][v]])
    L += ["", f"2B live: newest frame {lag:.2f} s old when a look starts (median).", "",
          "Rule (EXPERIMENTS.md E209, fixed before): (a) the 2B can replace the 4B when both run whenever free if the lower end "
          f"of 2B − 4B at 3 s is ≥ −0.02: {'met' if lo[(names[1], 3)] >= -0.02 else 'not met'}. (b) At the same GPU share as the 4B "
          f"every 4 s, the 2B is better if its interval is above 0, no worse if the lower end is ≥ −0.02: "
          f"{'better' if lo[(names[3], 3)] > 0 else 'no worse' if lo[(names[3], 3)] >= -0.02 else 'worse'}."]
    Path("results/understanding/e209_2b_live.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], *(sys.argv[3:4] or ["qwen35_2b_mlx4"]), *(map(float, sys.argv[4:5])))
    else:
        score()
