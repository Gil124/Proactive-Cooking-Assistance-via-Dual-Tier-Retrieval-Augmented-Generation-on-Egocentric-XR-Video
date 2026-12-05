"""E220: the two views plus the same two views zoomed on the hand zone (k2/EXPERIMENTS.md E220). GPU, then CPU.

E201 / E208's audit: the observer misses most takes and puts; at 320 px the object in the hand is small. Research
(Dexterous Focus, arXiv 2506.00827): a hand-focused crop beats the full egocentric view for fine-grained keysteps,
and both together beat either. No hand detector is used: the crop is E194's fixed hand zone (lower 50 %, middle 60 %
of the frame), cut from the 448 frame before resizing, so the zoom is real. Each look sees four images: 1 s ago, 1 s
ago zoomed, now, now zoomed (about twice E204's image tokens; compute is reported, not limited). Everything else as
E204. `look V [SECONDS]` → data/e185/e220_zoom/V.jsonl; `score` → results/understanding/e220_hand_zoom.md.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, verb_class, videos  # noqa: E402
from e189_prefix_cache import IMG, Cached  # noqa: E402
from e203_two_frames import SIDE  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

RUN = "e220_zoom"
ZOOM = DEFS.replace("two images: the view 1 second ago, then the view now.",
                    "four images: the view 1 second ago, the same view zoomed on the hands, the view now, and the view now "
                    "zoomed on the hands.", 1).replace(
    "The view 1 second ago:" + IMG + "The view now:" + IMG,
    "The view 1 second ago:" + IMG + "Zoomed on the hands:" + IMG + "The view now:" + IMG + "Zoomed on the hands:" + IMG, 1)
assert ZOOM.count(IMG) == 4 and "four images" in ZOOM


def zone(f):
    """E194's hand zone (lower 50 %, middle 60 %), keeping its shape, 320 px wide."""
    h, w = f.shape[:2]
    c = f[h // 2:, int(0.2 * w):int(0.8 * w)]
    return cv2.resize(c, (SIDE, round(SIDE * c.shape[0] / c.shape[1])), interpolation=cv2.INTER_CUBIC)


class Four(Cached):
    """Cached with four image slots: before, before zoomed, now, now zoomed (self.before / self.zb / self.zn)."""

    before = zb = zn = None

    def template(self, text):
        parts = text.split(IMG)
        content = [{"type": "text", "text": parts[0]}]
        for p in parts[1:]:
            content += [{"type": "image"}, {"type": "text", "text": p}]
        return self.obs._template(self.obs.processor, self.obs.config, [{"role": "user", "content": content}], num_images=4)

    def inputs(self, prompt, img):
        from PIL import Image
        kw = {}
        ims = [Image.fromarray(self.before), Image.fromarray(self.zb), img, Image.fromarray(self.zn)]
        i, pv, m, _ = self.prep(self.obs.model, self.obs.processor, prompt, ims, None, None, kw)
        return i, pv, m, kw


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUN if seconds is None else RUN + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = ZOOM
    obs._ask = ask = Four(obs)
    obs.reset()
    rows, prev = [], None
    for t, full in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = (cv2.resize(full, (SIDE, SIDE), interpolation=cv2.INTER_AREA), zone(full))
        if round(t) % 2 == 0:
            p = prev if prev is not None else f
            ask.before, ask.zb, ask.zn = p[0], p[1], f[1]
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f[0])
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
    arms = {"E204 (two frames + definitions)": "e204_defs", "+ the two views zoomed on the hands": RUN}
    rng = np.random.default_rng(0)
    L = ["# E220: the two views plus the same views zoomed on the hand zone (4B, 39 dev videos; objective)", "",
         "| Arm | s / look | GPU share | F1 3 s | above chance 1 s | above chance 3 s | take named during take | "
         "put named during put |", "|---|---|---|---|---|---|---|---|"]
    ex = {}
    for name, d in arms.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        k = {0: [0, 0], 1: [0, 0]}
        for v in V:
            for r in R[v]:
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under and under[-1]["c"] in (0, 1):
                    k[under[-1]["c"]][0] += under[-1]["c"] in verb_class(r["text"].get("action", ""))
                    k[under[-1]["c"]][1] += 1
        share = sum(r["ms"] for v in V for r in R[v]) / 1000 / sum(R[v][-1]["t"] + 2 for v in V)
        L.append(f"| {name} | {np.median([r['ms'] for v in V for r in R[v]]) / 1000:.2f} | {share:.0%} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} | "
                 f"{k[0][0] / max(1, k[0][1]):.1%} | {k[1][0] / max(1, k[1][1]):.1%} |")
    a, b = arms
    L += ["", "Per-video differences of F1 above chance (zoomed − E204):"]
    lo = None
    for tau in (1, 3):
        d = [ex[(b, tau)][v] - ex[(a, tau)][v] for v in V]
        lw, h = boot(d)
        lo = lw if tau == 3 else lo
        L.append(f"- τ {tau} s: {np.mean(d):+.3f} ({lw:+.3f} … {h:+.3f})")
    L += ["", f"Rule (EXPERIMENTS.md E220, fixed before): the zoomed views are proposed if zoomed − E204 at 3 s has an interval "
          f"above 0: {'met' if lo > 0 else 'not met'}. Compute is reported, not limited."]
    Path("results/understanding/e220_hand_zoom.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        score()
