"""E206: is the second frame needed, or only the verb definitions? (k2/EXPERIMENTS.md E206). GPU, then CPU scoring.

E204 / E205: two frames per look plus one sentence defining taking, putting and holding by the change between the views
lift F1 above chance at 3 s by about +0.03 over two frames alone (3 of 3 wordings met). E203: two frames alone add
+0.009. Here one frame at 448 (E197's dense run: E190's cached2 prompt, a look every 2 s, no minimum) with the same
definitions in a one-image form (E204's sentence without "between the two views"). If this matches E204, the second
frame is not needed. `look V [SECONDS]` → data/e185/e206_one_defs/V.jsonl; `score` → results/understanding/e206_one_frame_defs.md.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, videos  # noqa: E402
from e189_prefix_cache import REORDERED2, Cached  # noqa: E402
from e204_verb_defs import VERBS  # noqa: E402

ONE = REORDERED2.replace(VERBS, VERBS + " Taking means a hand is picking something up or out; putting means a hand is "
                         "setting something down or in; holding means the hands keep the same thing still.", 1)
assert ONE != REORDERED2


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / ("e206_one_defs" if seconds is None else "e206_one_defs_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = ONE
    obs._ask = Cached(obs)
    obs.reset()
    rows = []
    for t, f in sample_frames(SMALL / f"{v}.mp4", 0.5, max_seconds=seconds):
        obs.t_now = t
        t0 = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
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
    arms = {"one frame (E197)": "e189_cached2_2s", "one frame + definitions": "e206_one_defs",
            "two frames + definitions (E204)": "e204_defs"}
    rng = np.random.default_rng(0)
    L = ["# E206: one frame with the motion-verb definitions (4B, 39 dev videos; objective)", "",
         "| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex, ms = {}, {}
    for name, d in arms.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        ms[name] = np.median([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {ms[name]:.2f} | {f1(*np.sum([match(E[v], acts[v], 3) for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    a, b, c = arms
    L += ["", "Per-video differences of F1 above chance:"]
    lo = {}
    for x, y in ((c, b), (b, a)):
        for tau in (1, 3):
            d = [ex[(x, tau)][v] - ex[(y, tau)][v] for v in V]
            l, h = boot(d)
            lo[(x, tau)] = l
            L.append(f"- {x} − {y}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    L += ["", f"Rule (EXPERIMENTS.md E206, fixed before): the second frame is needed if E204 − one frame + definitions at 3 s "
          f"has an interval above 0: {'yes, needed' if lo[(c, 3)] > 0 else 'not shown'}."]
    Path("results/understanding/e206_one_frame_defs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None) if sys.argv[1] == "look" else score()
