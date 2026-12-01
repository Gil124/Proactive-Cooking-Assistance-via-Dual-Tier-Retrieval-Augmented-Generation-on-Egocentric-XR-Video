"""E203: two frames per look, 1 s apart, at the same image budget (k2/EXPERIMENTS.md E203). GPU, then scoring on CPU.

E201: the observer loses 75 % of the actions; take and put (78 % of them) are named on 10 % and 0 % of the looks made
during them, because one frame shows a hand holding, not taking or putting. Here each look sees the frame 1 s earlier
and the frame now, each at 320 × 320 (about 100 image tokens each, the same as one 448 × 448 frame's 196), with one
sentence in the prompt saying so. Everything else as E197's dense run (E190's cached2 prompt with the instructions
reused, a look every 2 s, merge rule with no minimum), which is the comparison.
`look V [SECONDS]`: writes data/e185/e203_two/V.jsonl. `score`: results/understanding/e203_two_frames.md.
"""
import json
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, verb_class, videos  # noqa: E402
from e189_prefix_cache import IMG, REORDERED2, Cached  # noqa: E402

SIDE = 320
TWO = REORDERED2.replace("then the image now.", "then two images: the view 1 second ago, then the view now.").replace(
    IMG, "The view 1 second ago:" + IMG + "The view now:" + IMG, 1)
assert TWO.count(IMG) == 2 and TWO != REORDERED2


class TwoFrames(Cached):
    """Cached with two image slots: the frame 1 s earlier (self.before), then the frame now."""

    before = None

    def template(self, text):
        a, b, c = text.split(IMG)
        msgs = [{"role": "user", "content": [{"type": "text", "text": a}, {"type": "image"}, {"type": "text", "text": b},
                                             {"type": "image"}, {"type": "text", "text": c}]}]
        return self.obs._template(self.obs.processor, self.obs.config, msgs, num_images=2)

    def inputs(self, prompt, img):
        from PIL import Image
        kw = {}
        i, pv, m, _ = self.prep(self.obs.model, self.obs.processor, prompt, [Image.fromarray(self.before), img], None, None, kw)
        return i, pv, m, kw


def look(v, seconds=None, prompt=None, tag="e203_two"):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (tag if seconds is None else tag + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = prompt or TWO
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    rows, prev = [], None
    small = lambda f: cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)  # noqa: E731
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = small(f)
        if round(t) % 2 == 0:  # a look every 2 s, as E197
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
    arms = {"one frame at 448 (E197 dense)": "e189_cached2_2s", "two frames at 320, 1 s apart": "e203_two"}
    rng = np.random.default_rng(0)
    L = ["# E203: two frames per look, 1 s apart, same image budget (4B, 39 dev videos, a look every 2 s; objective)", "",
         "| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s | looks during take / put naming it | "
         "looks during an action naming its class |", "|---|---|---|---|---|---|---|"]
    ex = {}
    for name, d in arms.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        tp, allr = [0, 0], [0, 0]
        for v in V:
            for r in R[v]:
                c = verb_class(r["text"].get("action", ""))
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under:
                    a = under[-1]
                    allr[0] += a["c"] in c
                    allr[1] += 1
                    if a["c"] in (0, 1):
                        tp[0] += a["c"] in c
                        tp[1] += 1
        ms = np.median([r["ms"] for v in V for r in R[v]]) / 1000
        L.append(f"| {name} | {ms:.2f} | {f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} | "
                 f"{tp[0] / tp[1]:.1%} | {allr[0] / allr[1]:.1%} |")
        if d == "e203_two":
            two_ms = ms
    a, b = list(arms)
    L += ["", "Per-video differences of F1 above chance (two frames − one frame):"]
    lo3 = None
    for tau in (1, 3):
        dd = [ex[(b, tau)][v] - ex[(a, tau)][v] for v in V]
        lo, hi = boot(dd)
        lo3 = lo if tau == 3 else lo3
        L.append(f"- τ {tau} s: {np.mean(dd):+.3f} ({lo:+.3f} … {hi:+.3f})")
    L += ["", f"Rule (EXPERIMENTS.md E203, fixed before): (a) above chance at 3 s, interval above 0: {'met' if lo3 > 0 else 'not met'}; "
          f"(b) median look ≤ 2.0 s ({two_ms:.2f} s): {'met' if two_ms <= 2.0 else 'not met'}."]
    from pathlib import Path
    Path("results/understanding/e203_two_frames.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        score()
