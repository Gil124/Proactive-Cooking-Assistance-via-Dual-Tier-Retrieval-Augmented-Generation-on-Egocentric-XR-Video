"""E207: the proposed look (two frames + motion-verb definitions) live, whenever the observer is free (k2/EXPERIMENTS.md E207).

E204 to E206: two frames 1 s apart at 320 plus E204's definition sentence beat one frame above chance (+0.041), and both
parts are needed (E206). Those runs looked on a 2 s grid. Here, as E199: the video plays on the wall clock at 4 fps; when
a look ends, the observer takes the newest frame and the frame 1 s (4 frames) before it, and looks again.
Writes data/e185/e207_live_defs/V.jsonl. Usage: uv run python scripts/e207_live_defs.py look V | score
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

FPS = 4.0


def camera(v, t0, ring, done):
    """Plays the video on the wall clock at 4 fps and keeps the last second of frames (320 px)."""
    from k2_bench.video import sample_frames
    for k, (t, f) in enumerate(sample_frames(SMALL / f"{v}.mp4", FPS)):
        wait = t0 + k / FPS - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        ring.append((k, t, cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)))
        del ring[:-5]
    done.set()


def look(v):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / "e207_live_defs" / f"{v}.jsonl"
    if out.exists() and out.stat().st_size:
        return
    _, f0 = next(iter(sample_frames(SMALL / f"{v}.mp4", FPS)))
    f0 = cv2.resize(f0, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
    obs = load_model("qwen35_4b_mlx4", "mps")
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
    while not done.is_set():
        snap = list(ring)
        k, t, f = snap[-1]  # the newest frame, and the one 1 s before it (or the oldest kept)
        ask.before = snap[0][2]
        obs.t_now = t
        s = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - s) * 1000, "lag": s - t0 - k / FPS,
                     "dt": t - snap[0][1], "text": getattr(o, "text", {})})
    th.join()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    arms = {"K2 v3 (every 4 s, 3 s minimum)": ("e189_current", 3.0), "live, one frame (E199)": ("e199_live", 0.0),
            "live, two frames + definitions": ("e207_live_defs", 0.0)}
    rng = np.random.default_rng(0)
    L = ["# E207: the proposed look live, whenever the observer is free (4B, 39 dev videos; objective)", "",
         "| Arm | looks / video | s / look (median, p90) | F1 3 s | above chance 1 s | above chance 3 s |",
         "|---|---|---|---|---|---|"]
    ex, R = {}, {}
    for name, (d, min_s) in arms.items():
        R[name] = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[name][v], {r["t"] for r in R[name][v]}, min_s) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[name][v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        ms = np.array([r["ms"] for v in V for r in R[name][v]]) / 1000
        L.append(f"| {name} | {np.mean([len(R[name][v]) for v in V]):.0f} | {np.median(ms):.2f}, {np.percentile(ms, 90):.2f} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    a, b, c = arms
    L += ["", "Per-video differences of F1 above chance:"]
    lo = {}
    for y in (a, b):
        for tau in (1, 3):
            d = [ex[(c, tau)][v] - ex[(y, tau)][v] for v in V]
            l, h = boot(d)
            lo[(y, tau)] = l
            L.append(f"- {c} − {y}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    live = [r for v in V for r in R[c][v]]
    ms, lag = np.median([r["ms"] for r in live]) / 1000, np.median([r["lag"] for r in live])
    L += ["", f"Live: median frame age when a look starts {lag:.2f} s; gap between the two frames, median "
          f"{np.median([r['dt'] for r in live]):.2f} s."]
    met = lo[(b, 3)] > 0 and ms <= 2.0 and lag <= 0.25
    L += ["", f"Rule (EXPERIMENTS.md E207, fixed before): against E199 at 3 s, interval above 0; median look ≤ 2.0 s ({ms:.2f} s); "
          f"median frame age ≤ 0.25 s: {'met' if met else 'not met'}."]
    Path("results/understanding/e207_live_defs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    look(sys.argv[2]) if sys.argv[1] == "look" else score()
