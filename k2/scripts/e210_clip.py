"""E210: the two frames as one 2-frame video clip instead of two images (k2/EXPERIMENTS.md E210). GPU, then CPU scoring.

The author (2026-12-04): keep K2's results with less computing. Research pass (results/understanding/
e210_compute_research.md): Qwen3.5's vision tower has a temporal patch of 2, so a 2-frame clip is encoded as one set of
patches (about 100 image tokens for both 320 px frames instead of 200) with half the vision work; no training. Risk:
the change between the frames sits inside each patch, while the motion-verb definitions rely on seeing it.
Everything else as E204 (E203's frames 1 s apart at 320, the definitions, a look every 2 s, instructions reused, no
minimum). `look V [SECONDS]` → data/e185/e210_clip/V.jsonl; `score` → results/understanding/e210_clip.md.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, videos  # noqa: E402
from e189_prefix_cache import IMG, Cached  # noqa: E402
from e203_two_frames import SIDE  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

CLIP = DEFS.replace("then two images: the view 1 second ago, then the view now.",
                    "then a short clip of two views: the view 1 second ago, then the view now.").replace(
    "The view 1 second ago:" + IMG + "The view now:" + IMG, "The clip (the view 1 second ago, then the view now):" + IMG, 1)
assert CLIP.count(IMG) == 1 and "two images" not in CLIP


class Clip(Cached):
    """Cached with one video slot: the frame 1 s earlier (self.before) and the frame now, as a 2-frame clip."""

    before = None

    def template(self, text):
        return super().template(text).replace("<|image_pad|>", "<|video_pad|>")

    def inputs(self, prompt, img):
        kw = {}
        clip = np.stack([self.before, np.asarray(img)])
        i, pv, m, kw = self.prep(self.obs.model, self.obs.processor, prompt, None, None, [clip], kw)
        self.vgrid = kw.get("video_grid_thw")
        return i, pv, m, kw

    def __call__(self, frame_rgb, question):
        lm = self.obs.model.language_model
        rope = lm.get_rope_index  # Cached passes image grids only; the clip's positions need its video grid
        lm.get_rope_index = lambda i, img=None, vid=None, attention_mask=None: rope(
            i, img, self.vgrid if vid is None else vid, attention_mask)
        try:
            return super().__call__(frame_rgb, question)
        finally:
            del lm.get_rope_index


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / ("e210_clip" if seconds is None else "e210_clip_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = CLIP
    obs._ask = ask = Clip(obs)
    obs.reset()
    rows, prev = [], None
    small = lambda f: cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)  # noqa: E731
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = small(f)
        if round(t) % 2 == 0:  # a look every 2 s, as E204
            ask.before = prev if prev is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
        prev = f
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
    arms = {"two images (E204)": "e204_defs", "one 2-frame clip": "e210_clip", "one frame (E197)": "e189_cached2_2s"}
    rng = np.random.default_rng(0)
    L = ["# E210: the two frames as one 2-frame clip (4B, 39 dev videos, a look every 2 s; objective)", "",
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
    for x, y in ((b, a), (b, c)):
        for tau in (1, 3):
            d = [ex[(x, tau)][v] - ex[(y, tau)][v] for v in V]
            l, h = boot(d)
            lo[(y, tau)] = l
            L.append(f"- {x} − {y}, τ {tau} s: {np.mean(d):+.3f} ({l:+.3f} … {h:+.3f})")
    saved = 1 - ms[b] / ms[a]
    met = saved >= 0.15 and lo[(a, 3)] >= -0.02
    L += ["", f"Rule (EXPERIMENTS.md E210, fixed before): the clip replaces two images if a look is ≥ 15 % faster ({saved:.0%}) "
          f"and the lower end of clip − two images at 3 s is ≥ −0.02: {'met' if met else 'not met'}."]
    Path("results/understanding/e210_clip.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None) if sys.argv[1] == "look" else score()
