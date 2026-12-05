"""E215: the proposed look live with E200's skip rule (k2/EXPERIMENTS.md E215). GPU, then CPU scoring.

E214 (re-scored, every 2 s): the skip rule (thumbnail change, 50 % target, a look at least every 4 s) keeps E204's score
with 70 % of the looks. Here it runs live: the video plays on the wall clock at 4 fps (E207's camera thread); on a 2 s
clock, the newest frame's 32 × 32 grey thumbnail is compared with the last looked-at one; the look is made only if E200's
rule keeps it (E200's `kept`, made incremental), else the GPU stays idle until the next tick. A look that overruns a tick
starts the next tick when it ends. The GPU share is measured: total look time ÷ video length.
`look V [SECONDS]` → data/e185/e215_live_skip/V.jsonl; `score` → results/understanding/e215_live_skip.md.
"""
import bisect
import json
import sys
import threading
import time
from collections import deque
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, videos  # noqa: E402
from e194_moments import local_change  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402
from e207_live_defs import FPS, camera  # noqa: E402

RUN, TICK, G, SAVE = "e215_live_skip", 2.0, 4.0, 0.5


def thumb(f):
    g = cv2.cvtColor(cv2.resize(f, (160, 160)), cv2.COLOR_RGB2GRAY)
    return cv2.resize(g, (32, 32), interpolation=cv2.INTER_AREA)


class Skip:
    """E200's `kept`, one tick at a time."""

    def __init__(self):
        self.win, self.order, self.k, self.ref, self.last = deque(), [], 0, None, None

    def __call__(self, t, th):
        if self.ref is None:
            self.ref = th
        c = local_change(th, self.ref)
        o = self.order
        thr = o[min(len(o) - 1, int(SAVE * (len(o) - 1)))] if len(o) >= 20 else -np.inf
        keep = self.k < 20 or c > thr or t - self.last >= G
        if keep:
            self.ref, self.last = th, t
        self.win.append(c)
        bisect.insort(o, c)
        if len(self.win) > 300:
            del o[bisect.bisect_left(o, self.win.popleft())]
        self.k += 1
        return keep


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUN if seconds is None else RUN + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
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
    done, rows, ring, skip, ticks = threading.Event(), [], [], Skip(), 0
    t0 = time.perf_counter()
    th = threading.Thread(target=camera, args=(v, t0, ring, done), daemon=True)
    th.start()
    while not ring:
        time.sleep(0.01)
    while not done.is_set() and (seconds is None or time.perf_counter() - t0 < seconds):
        wait = t0 + ticks * TICK - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        ticks = max(ticks + 1, int((time.perf_counter() - t0) / TICK) + 1)
        snap = list(ring)
        k, t, f = snap[-1]
        if not skip(t, thumb(f)):
            continue
        ask.before = snap[0][2]
        obs.t_now = t
        s = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - s) * 1000, "lag": s - t0 - k / FPS,
                     "dt": t - snap[0][1], "text": getattr(o, "text", {})})
    th.join(timeout=5)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    busy = sum(r["ms"] for r in rows) / 1000 / max(1e-9, time.perf_counter() - t0)
    print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms, GPU share", f"{busy:.0%}", flush=True)


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from e209_2b_live import thin
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    load = lambda d: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}  # noqa: E731
    live, sk, cur = load("e207_live_defs"), load(RUN), load("e189_current")
    T = {v: live[v][-1]["t"] + 1 for v in V}
    arms = {"whenever free (E207)": live, "skip rule live": sk, "every 4 s (E207 thinned)": {v: thin(live[v], 4.0) for v in V},
            "K2 v3 (every 4 s, one frame, 3 s minimum)": cur}
    rng = np.random.default_rng(0)
    L = ["# E215: the proposed look live with E200's skip rule (4B, 39 dev videos; objective)", "",
         "GPU share = total look time ÷ total video time (thinned arm: its looks' times).", "",
         "| Arm | looks / video | GPU share | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|---|"]
    ex, share = {}, {}
    for name, R in arms.items():
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 3.0 if name.startswith("K2 v3") else 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], T[v], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        share[name] = sum(r["ms"] for v in V for r in R[v]) / 1000 / sum(T.values())
        L.append(f"| {name} | {np.mean([len(R[v]) for v in V]):.0f} | {share[name]:.0%} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    L += ["", "Per-video differences of F1 above chance:"]
    lo = None
    for b in ("whenever free (E207)", "every 4 s (E207 thinned)", "K2 v3 (every 4 s, one frame, 3 s minimum)"):
        for tau in (1, 3):
            d = [ex[("skip rule live", tau)][v] - ex[(b, tau)][v] for v in V]
            l, h = boot(d)
            if b.startswith("whenever") and tau == 3:
                lo = l
            L.append(f"- skip rule live − {b}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    lag = np.median([r["lag"] for v in V for r in sk[v]])
    s = share["skip rule live"]
    L += ["", f"Skip rule live: newest frame {lag:.2f} s old when a look starts (median).", "",
          "Rule (EXPERIMENTS.md E215, fixed before): the skip rule live is proposed as K2's schedule if its GPU share is ≤ 70 % "
          f"({s:.0%}) and the lower end of skip − whenever free at 3 s is ≥ −0.02 ({lo:+.3f}): "
          + ("met" if s <= 0.70 and lo >= -0.02 else "not met") + "."]
    Path("results/understanding/e215_live_skip.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        score()
