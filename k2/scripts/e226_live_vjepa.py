"""E226: the 4B's look plus V-JEPA 2's take / put check, live on one GPU (k2/EXPERIMENTS.md E226).

E207's live loop. After each 4B look at time t, V-JEPA 2 reads E223's clip (16 frames at 4 fps, t - 2 s to t + 1.75 s;
the 4B's look takes about that long, so the clip is ready when it ends), E223's fixed rule corrects the verb, and the
next look starts. `look V [SECONDS]` -> data/e185/e226_live_vjepa/V.jsonl (smoke -> _smoke); `score`.
"""
import json
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np

sys.path[:0] = ["src", "scripts"]
from e185_hd_epic import OUT, SMALL, boot, f1, match, signflip, videos  # noqa: E402
from e223_vjepa_motion import FPS, MODEL, N, PUT, REV, TAKE, override  # noqa: E402
from e223_vjepa_motion import SIDE as CLIP  # noqa: E402

RUN, BASE = "e226_live_vjepa", "e207_live_defs"


def look(v, seconds=None):
    import torch
    from e203_two_frames import SIDE, TwoFrames
    from e204_verb_defs import DEFS
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    from transformers import AutoModelForVideoClassification
    out = OUT / (RUN if seconds is None else RUN + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    m = AutoModelForVideoClassification.from_pretrained(MODEL, revision=REV, dtype=torch.float16).to("mps").eval()
    names = [m.config.id2label[i] for i in range(len(m.config.id2label))]
    mean, std = (torch.tensor(x, device="mps", dtype=torch.float16).view(1, 1, 3, 1, 1)
                 for x in ((0.485, 0.456, 0.406), (0.229, 0.224, 0.225)))

    def classify(frames):
        x = torch.from_numpy(np.stack(frames)).to("mps").permute(0, 3, 1, 2)[None].to(torch.float16) / 255
        with torch.no_grad():
            p = m(pixel_values_videos=(x - mean) / std).logits.float().softmax(-1)[0].cpu().numpy()
        return names[int(p.argmax())]

    small = lambda f, s: cv2.resize(f, (s, s), interpolation=cv2.INTER_AREA)  # noqa: E731
    _, f0 = next(iter(sample_frames(SMALL / f"{v}.mp4", FPS)))
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = DEFS
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    ask.before = small(f0, SIDE)
    obs.observe(small(f0, SIDE))  # both models warm before the clock starts
    classify([small(f0, CLIP)] * N)
    obs.reset()
    ring, rows, done, t0 = [], [], threading.Event(), time.perf_counter()

    def camera():
        for k, (t, f) in enumerate(sample_frames(SMALL / f"{v}.mp4", FPS, max_seconds=seconds)):
            wait = t0 + k / FPS - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
            ring.append((k, t, small(f, SIDE), small(f, CLIP)))
            del ring[:-40]  # 10 s, so a slow look cannot lose its clip
        done.set()

    th = threading.Thread(target=camera, daemon=True)
    th.start()
    while not ring:
        time.sleep(0.01)
    while not done.is_set():
        snap = list(ring)
        k, t, f, _ = snap[-1]
        ask.before = snap[max(0, len(snap) - 5)][2]
        obs.t_now = t
        s = time.perf_counter()
        o = obs.observe(f)
        ms = (time.perf_counter() - s) * 1000
        last = k + N // 2 - 1
        while ring[-1][0] < last and not done.is_set():
            time.sleep(0.005)
        have = {q[0]: q[3] for q in list(ring)}
        ks = np.array(sorted(have))
        s2 = time.perf_counter()
        top = classify([have[int(ks[np.abs(ks - j).argmin()])] for j in range(k - N // 2, k + N // 2)])
        e = time.perf_counter()
        rows.append({"t": t, "ms": ms, "clip_ms": (e - s2) * 1000, "wait_ms": (s2 - s) * 1000 - ms, "lag": s - t0 - k / FPS,
                     "answer": e - t0 - k / FPS, "top": top, "text": getattr(o, "text", {})})
    th.join()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    q = {c: np.median([r[c] for r in rows]) for c in ("ms", "clip_ms", "wait_ms", "answer")}
    print(f"{v} {len(rows)} looks, 4B {q['ms']:.0f} ms, clip {q['clip_ms']:.0f} ms, wait {q['wait_ms']:.0f} ms, "
          f"answer {q['answer']:.2f} s after its frame", flush=True)


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from e222_closing_audit import acts_for
    V = videos()
    acts = acts_for(V)
    load = lambda d: {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}  # noqa: E731
    raw = load(RUN)
    arms = {"4B alone, live (E207)": load(BASE), "4B looks of this run, no V-JEPA 2": raw,
            "4B + V-JEPA 2, live": {v: [override(r, r) for r in raw[v]] for v in V}}
    assert TAKE and PUT
    L = ["# E226: the 4B and V-JEPA 2 live on one GPU (39 dev videos; objective)", "",
         "| Arm | looks / video | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex, rng = {}, np.random.default_rng(0)
    for name, R in arms.items():
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = [excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V]
            ex[name, tau] = np.array([r[0] - r[1] for r in rs])
        L.append(f"| {name} | {np.mean([len(R[v]) for v in V]):.0f} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | {ex[name, 1].mean():.3f} | {ex[name, 3].mean():.3f} |")
    a, b, c = arms
    L += ["", "Per-video differences of F1 above chance:"]
    met = False
    for y in (a, b):
        for tau in (1, 3):
            d = list(ex[c, tau] - ex[y, tau])
            lo, hi = boot(d)
            met = lo > 0 if (y, tau) == (a, 3) else met
            L.append(f"- {c} − {y}, τ {tau} s: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), sign-flip p {signflip(d):.3f}")
    r = [x for v in V for x in raw[v]]
    q = {k: np.median([x[k] for x in r]) for k in ("ms", "clip_ms", "answer")}
    busy = sum(x["ms"] + x["clip_ms"] for x in r) / 1000 / sum(raw[v][-1]["t"] + 2 for v in V)
    L += ["", f"4B {q['ms'] / 1000:.2f} s, clip {q['clip_ms'] / 1000:.2f} s, answer {q['answer']:.2f} s after its frame (medians); "
          f"GPU share {busy:.0%}.", "", f"Rule (EXPERIMENTS.md E226, fixed before): {'met' if met else 'not met'}."]
    Path("results/understanding/e226_live_vjepa.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    look(a[1], float(a[2]) if len(a) > 2 else None) if a[0] == "look" else score()
