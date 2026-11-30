"""E199: looking whenever the observer is free, in real time, with the frame signals running beside it (k2/EXPERIMENTS.md E199).

E197's 2 s grid is not quite live: 27 % of its looks take over 2 s. Here the video plays on a wall clock; when a look
ends, the observer takes the newest frame and looks again, so it never falls behind and never waits. A thread
plays the video at 4 fps like a camera and computes the per-frame signals (Farneback flow on grey 160 px, residual and
hand-zone motion, 32 × 32 thumbnail, as E194) on every frame beside it, to measure how much they slow a look and whether they keep up.
4B at 448, E190's cached2 prompt. Writes data/e185/e199_live/V.jsonl (looks) and V.signals.json (per-frame times).
Usage: uv run python scripts/e199_live.py look V | score
"""
import json
import sys
import threading
import time

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, signflip, videos  # noqa: E402

FPS = 4.0


def camera(v, t0, latest, done, times):
    """Plays the video on the wall clock at 4 fps (as a camera would), keeps the newest frame, and computes the signals."""
    import cv2
    from k2_bench.video import sample_frames
    prev, k = None, 0
    for k, (t, f) in enumerate(sample_frames(SMALL / f"{v}.mp4", FPS)):
        wait = t0 + k / FPS - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        latest[:] = [k, t, f]
        s = time.perf_counter()
        g = cv2.cvtColor(cv2.resize(f, (160, 160)), cv2.COLOR_RGB2GRAY)
        cv2.resize(g, (32, 32), interpolation=cv2.INTER_AREA)
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            r = np.linalg.norm(fl - np.median(fl.reshape(-1, 2), axis=0), axis=2)
            float(r.mean()), float(r[80:, 32:128].mean())
        prev = g
        e = time.perf_counter()
        times.append(((e - s) * 1000, e - t0 - k / FPS))  # signal time, and how late the frame is done
    latest.append(k + 1)  # frame count
    done.set()


def look(v):
    from e189_prefix_cache import observer
    out = OUT / "e199_live" / f"{v}.jsonl"
    if out.exists() and out.stat().st_size:
        return
    from k2_bench.video import sample_frames
    _, f0 = next(iter(sample_frames(SMALL / f"{v}.mp4", FPS)))
    obs = observer("cached2")
    obs.reset()
    obs.observe(f0)  # warm-up and prefix snapshot, before the clock starts
    obs.reset()
    done, sig_ms, rows, latest = threading.Event(), [], [], []
    t0 = time.perf_counter()
    th = threading.Thread(target=camera, args=(v, t0, latest, done, sig_ms), daemon=True)
    th.start()
    while not latest:
        time.sleep(0.01)
    while not done.is_set():
        k, t, f = latest[:3]  # the newest frame that has arrived
        obs.t_now = t
        s = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - s) * 1000, "lag": s - t0 - k / FPS, "text": getattr(o, "text", {})})
    th.join()
    frames = latest[3]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (OUT / "e199_live" / f"{v}.signals.json").write_text(json.dumps({"ms": sig_ms, "frames": frames}))
    print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms; signals median",
          round(float(np.median([x[0] for x in sig_ms])), 1), "ms,", len(sig_ms), "of", frames, "frames", flush=True)


def score():
    from e196_min_event import entries
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    load = lambda d, v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")]  # noqa: E731
    runs = {"K2 v3 (every 4 s, 3 s minimum)": ("e189_current", 3.0), "E197 dense (2 s grid, no minimum)": ("e189_cached2_2s", 0.0),
            "live (whenever free, signals beside, no minimum)": ("e199_live", 0.0)}
    L = ["# E199: looking whenever free, in real time, with the frame signals beside it (4B, 39 dev videos; objective)", "",
         "| Arm | looks / video | s / look (median, p90) | F1 1 s | F1 3 s | F1 5 s |", "|---|---|---|---|---|---|"]
    vf = {}
    for name, (d, min_s) in runs.items():
        R = {v: load(d, v) for v in V}
        ents = {v: entries(R[v], {r["t"] for r in R[v]}, min_s) for v in V}
        vf[name] = {v: f1(*match(ents[v], acts[v], 3)) for v in V}
        ms = np.array([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {np.mean([len(R[v]) for v in V]):.0f} | {np.median(ms):.2f}, {np.percentile(ms, 90):.2f} | " +
                 " | ".join(f"{f1(*np.sum([match(ents[v], acts[v], tau) for v in V], 0)):.3f}" for tau in (1, 3, 5)) + " |")
    names = list(runs)
    L += ["", "Per-video F1 at 3 s, paired differences:"]
    for a, b in [(names[2], names[0]), (names[2], names[1])]:
        d = [vf[a][v] - vf[b][v] for v in V]
        lo, hi = boot(d)
        L.append(f"- {a} − {b}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}")
    live = [r for v in V for r in load("e199_live", v)]
    sig = [json.loads((OUT / "e199_live" / f"{v}.signals.json").read_text()) for v in V]
    sms = np.concatenate([[x[0] for x in s["ms"]] for s in sig])
    late = np.concatenate([[x[1] for x in s["ms"]] for s in sig])
    done = np.mean(late <= 1 / FPS)
    gap = np.concatenate([np.diff([r["t"] for r in load("e199_live", v)]) for v in V])
    ms = np.median([r["ms"] for r in live]) / 1000
    L += ["", f"Live: median gap between looks {np.median(gap):.2f} s (p90 {np.percentile(gap, 90):.2f}); age of the frame "
          f"when the look starts, median {np.median([r['lag'] for r in live]):.2f} s. Signals beside the observer: median "
          f"{np.median(sms):.1f} ms per frame (p99 {np.percentile(sms, 99):.1f}), {done:.1%} of frames done within one frame (0.25 s)."]
    lo = boot([vf[names[2]][v] - vf[names[0]][v] for v in V])[0]
    L += ["", "Rule (EXPERIMENTS.md E199, fixed before): (a) live − K2 v3 has an interval above 0: "
          f"{'met' if lo > 0 else 'not met'}; (b) median look time with the signals beside it ≤ 2.0 s ({ms:.2f} s) and the "
          f"signals keep up (median ≤ 250 ms, ≥ 99 % of frames done within 0.25 s): "
          f"{'met' if ms <= 2.0 and np.median(sms) <= 250 and done >= 0.99 else 'not met'}."]
    Path = __import__("pathlib").Path
    Path("results/understanding/e199_live.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    look(sys.argv[2]) if sys.argv[1] == "look" else score()
