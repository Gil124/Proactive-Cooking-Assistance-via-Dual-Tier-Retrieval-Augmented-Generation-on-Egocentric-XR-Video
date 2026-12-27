"""E224: a 2-bit 27B Qwen as observer (k2/EXPERIMENTS.md E224). E222's 9B arm with only the model name changed.

`look V [SECONDS]` → data/e185/e224_27b/V.jsonl (smoke → e224_27b_smoke; exits 3 if the median look is over MAX_S).
`score` → results/understanding/e224_27b_observer.md: 27B − 4B (E204's form) on the first N9 dev videos.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, SMALL, boot, verb_class, videos  # noqa: E402
from e222_closing_audit import N9, TAU, acts_for, rows  # noqa: E402

MODEL, RUN, MAX_S = "bonsai25_27b_mlx2", "e224_27b", 10.0


def look(v, seconds=None):
    import mlx.core as mx
    from e203_two_frames import SIDE, TwoFrames
    from e204_verb_defs import DEFS
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUN if seconds is None else f"{RUN}_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model(MODEL, "mps")
    obs.prompt = DEFS
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    part = OUT / f"{RUN}_part" / f"{v}.jsonl"  # every look saved at once, so a GPU timeout loses one look, not the video
    part.parent.mkdir(parents=True, exist_ok=True)
    R, prev = ([json.loads(x) for x in part.open()] if seconds is None and part.exists() else []), None
    seen = {r["t"] for r in R}
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        if round(t) % 2 == 0 and t not in seen:
            ask.before = prev if prev is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            R.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
            if seconds is None:
                with part.open("a") as h:
                    h.write(json.dumps(R[-1]) + "\n")
        prev = f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in R) + "\n")
    med = np.median([r["ms"] for r in R]) / 1000
    empty = np.mean([not r["text"].get("action") for r in R])
    print(f"{v} {len(R)} looks, median {med:.2f} s, no action {empty:.0%}, peak {mx.get_peak_memory() / 1e9:.1f} GB", flush=True)
    if seconds is not None and (med > MAX_S or empty > 0.5):
        sys.exit(3)


def score():
    from e196_min_event import entries
    from e202_chance import excess
    V = [v for v in videos()[:N9] if (OUT / RUN / f"{v}.jsonl").exists()]
    acts = acts_for(V)
    RR = {"4B": rows("e204_defs", V), "27B": rows(RUN, V)}
    ex, L = {}, [f"# E224: 2-bit 27B against the 4B, same form, {len(V)} dev videos, τ 3 s (objective)", "",
                 "| Observer | F1 above chance | take named | put named | s a look |", "|---|---|---|---|---|"]
    for name, R in RR.items():
        rng = np.random.default_rng(0)
        rs = [excess(entries(R[v], {r["t"] for r in R[v]}, 0.0), acts[v], R[v][-1]["t"], TAU, rng) for v in V]
        ex[name] = np.array([r[0] - r[1] for r in rs])
        k = {0: [0, 0], 1: [0, 0]}
        for v in V:
            for r in R[v]:
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under and under[-1]["c"] in k:
                    c = under[-1]["c"]
                    k[c][0] += c in verb_class(r["text"].get("action", ""))
                    k[c][1] += 1
        ms = np.median([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {ex[name].mean():.3f} | {k[0][0] / max(1, k[0][1]):.1%} | {k[1][0] / max(1, k[1][1]):.1%} | {ms:.2f} |")
    d = list(ex["27B"] - ex["4B"])
    lo, hi = boot(d)
    L += ["", f"27B − 4B: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}). Rule: a stronger model helps if the interval is above 0."]
    Path("results/understanding/e224_27b_observer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    look(a[1], float(a[2]) if len(a) > 2 else None) if a[0] == "look" else score()
