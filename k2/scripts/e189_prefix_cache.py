"""E189: reuse the fixed part of the prompt between looks (k2/EXPERIMENTS.md E189). No API; Mac (MLX).

E188: reading the prompt is 77 % of a look and about half of what is read is the fixed instruction text, which in the
K2 v3 prompt comes after the item list (so nothing can be reused). Here the instructions come first, then the item list,
then the image; the model's state after the instructions is computed once and copied into every look, so each look
reads only the item list, the image and a closing line.

`look ARM V`: the 4B every 4 s on HD-EPIC video V (448 × 448), ARM = current (K2 v3 prompt, unchanged) or cached
(reordered prompt + reused prefix), writing data/e185/e189_ARM/V.jsonl (t, ms, text).
`check`: the first 20 looks of the first video, reordered prompt with and without the reuse: identical outputs.
`score`: F1 at 1 / 3 / 5 s as E185 (verb-class entries vs narrated action starts) and median time per look, on the 12
E187 videos; per-video paired differences. Writes results/understanding/e189_prefix_cache.md.
"""
import copy
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ["K2_OBSERVE"] = "food_any"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, entries, f1, match, signflip  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

EVERY, MAXTOK = 4.0, 80
IMG = "<<IMAGE>>"
# The K2 v3 food_any instructions, unchanged in content, moved before the item list.
REORDERED = """You are looking through the eyes of a person cooking. You will see a list of things seen earlier in this session, then the image now. Answer in exactly three lines, in this order:

Food: in at most 12 words, name the food the hands are working with, or else the food in the pan or bowl, and how it looks (colour, texture, how cut or cooked). Write none visible only if no food can be seen at all.

Action: what the hands are doing right now: one verb from this list, then the object, in at most 8 words: cutting, peeling, cracking, stirring, whisking, pouring, adding, taking, putting, opening, washing, holding, other.

Thing: the main food or container the hands are working with. Write its name, a colon, how it looks or where it is (at most 6 words), then = and its number in the list if it is the same physical thing, or = new if it is not in the list. For example:

Thing: glass jar: half full of oil, on the counter = new

If the hands are not working with any food or container, write: Thing: none

Things seen earlier in this session:

{menu}""" + IMG + "Answer now for this image, in exactly three lines."
# E190: the same, with the answer format restated after the image (not reused: it follows the image).
REORDERED2 = REORDERED.split(IMG)[0] + IMG + ("Answer now for this image, in exactly three lines:\n"
                                              "Food: the food and how it looks\n"
                                              "Action: one verb from the list, then the object\n"
                                              "Thing: name: how it looks or where it is = its number in the list, or = new")


class Cached:
    """The observer's _ask with the instruction prefix computed once and copied into each look."""

    def __init__(self, obs, reuse=True):
        from mlx_vlm.generate.dispatch import _prepare_generation_inputs
        self.obs, self.reuse, self.prep, self.snap, self.L = obs, reuse, _prepare_generation_inputs, None, None
        self.tok = getattr(obs.processor, "tokenizer", obs.processor)

    def template(self, text):
        a, b = text.split(IMG)
        msgs = [{"role": "user", "content": [{"type": "text", "text": a}, {"type": "image"}, {"type": "text", "text": b}]}]
        return self.obs._template(self.obs.processor, self.obs.config, msgs, num_images=1)

    def inputs(self, prompt, img):
        kw = {}
        i, pv, m, _ = self.prep(self.obs.model, self.obs.processor, prompt, [img], None, None, kw)
        return i, pv, m, kw

    def prefix(self, img):
        """Length of the shared prefix (two different item lists) and the model state after it."""
        from mlx_vlm.generate.ar import generate_step
        from mlx_vlm.models import cache as C
        a = self.inputs(self.template(self.obs.prompt.replace("{menu}", "1 bowl")), img)[0].flatten().tolist()
        b = self.inputs(self.template(self.obs.prompt.replace("{menu}", "2 knife, 3 pan")), img)[0].flatten().tolist()
        self.L = next(k for k in range(min(len(a), len(b))) if a[k] != b[k])
        import mlx.core as mx
        held = {}

        def keep(n, cache):  # the state after exactly L tokens (generation runs one token past the prompt)
            held["c"] = [copy.deepcopy(x) for x in cache]

        for _ in generate_step(mx.array([a[:self.L + 1]]), self.obs.model, None, None, max_tokens=1, temperature=0.0,
                               prompt_cache=C.make_prompt_cache(self.obs.model.language_model),
                               prompt_cache_checkpoint=keep, prompt_cache_checkpoint_len=self.L):
            break
        offs = {int(x.offset) for x in held["c"] if hasattr(x, "offset")}
        assert offs == {self.L}, (offs, self.L)  # the state holds exactly the prefix
        self.snap = held["c"]

    def __call__(self, frame_rgb, question):
        from mlx_vlm.generate.ar import generate_step
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.snap is None:
            self.prefix(img)
        i, pv, m, kw = self.inputs(self.template(question), img)
        lm = self.obs.model.language_model
        if self.reuse:
            c = [copy.deepcopy(x) for x in self.snap]
            pos, rd = lm.get_rope_index(i, kw.get("image_grid_thw"), None, m)
            kw = {**kw, "position_ids": pos, "rope_deltas": rd}
            for k, v in (("_rope_deltas", rd), ("_position_ids", pos)):
                if hasattr(lm, k):
                    setattr(lm, k, v)
            ids, mask = i[:, self.L:], (m[:, self.L:] if m is not None else None)
        else:
            from mlx_vlm.models import cache as C
            c, ids, mask = C.make_prompt_cache(lm), i, m
        e = getattr(self.tok, "eos_token_ids", None)
        stop = {self.tok.eos_token_id, *([e] if isinstance(e, int) else (e or [])),
                self.tok.convert_tokens_to_ids("<|im_end|>")}
        out = []
        for t, _ in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK, temperature=0.0, prompt_cache=c, **kw):
            t = int(t.item() if hasattr(t, "item") else t)
            if t in stop:
                break
            out.append(t)
        return self.tok.decode(out)


def observer(arm):
    from k2_bench.models import load_model
    obs = load_model("qwen35_4b_mlx4", "mps")
    if arm != "current":
        obs.prompt = REORDERED2 if arm == "cached2" else REORDERED
        obs._ask = Cached(obs, reuse=arm != "plain")
    return obs


def look(arm, v):
    from k2_bench.video import sample_frames
    out = OUT / f"e189_{arm}" / f"{v}.jsonl"
    if out.exists() and out.stat().st_size:
        return
    obs = observer(arm.removesuffix("_2s"))  # E197: arm cached2_2s = cached2 with a look every 2 s
    obs.reset()
    rows = []
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0 / (2.0 if arm.endswith("_2s") else EVERY)):
        obs.t_now = t
        t0 = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, arm, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def check():
    from k2_bench.video import sample_frames
    v = json.loads((OUT / "e187_videos.json").read_text())[0]
    res = {}
    for arm in ("plain", "cached"):
        obs = observer(arm)
        obs.reset()
        res[arm] = []
        for k, (t, f) in enumerate(sample_frames(SMALL / f"{v}.mp4", 1.0 / EVERY)):
            if k >= 20:
                break
            obs.t_now = t
            res[arm].append(obs.observe(f).text.get("raw", ""))
    same = sum(a == b for a, b in zip(res["plain"], res["cached"]))
    Path(OUT / "e189_check.json").write_text(json.dumps({"video": v, "same": same, "n": 20, **res}, indent=1))
    print("identical outputs:", same, "/ 20", flush=True)


def score(tag="e189", arms=(("current", "K2 v3 (item list first)"), ("cached", "instructions first, reused")), V=None):
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    V = V or sorted(json.loads((OUT / "e187_videos.json").read_text()))
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    vf, msd = {}, {}
    L = [f"# {tag.upper()}: reuse the fixed part of the prompt between looks (4B, every 4 s, 448 × 448, HD-EPIC)", "",
         f"{len(V)} videos. Objective (timings and timed actions).", "",
         "| Prompt | s / look (median) | F1 1 s | F1 3 s | F1 5 s |", "|---|---|---|---|---|"]
    for arm, name in arms:
        rows = {v: [json.loads(x) for x in open(OUT / f"e189_{arm}" / f"{v}.jsonl")] for v in V}
        ents = {v: entries(rows[v], {r["t"] for r in rows[v]}) for v in V}
        cells = [f"{f1(*np.sum([match(ents[v], acts[v], tau) for v in V], 0)):.3f}" for tau in (1, 3, 5)]
        vf[arm] = {v: f1(*match(ents[v], acts[v], 3)) for v in V}
        msd[arm] = np.median([r["ms"] for v in V for r in rows[v]])
        L.append(f"| {name} | {msd[arm] / 1000:.2f} | " + " | ".join(cells) + " |")
    chk = json.loads((OUT / "e189_check.json").read_text()) if (OUT / "e189_check.json").exists() else None
    new = arms[1][0]
    d = [vf[new][v] - vf["current"][v] for v in V]
    lo, hi = boot(d)
    ok = msd[new] <= 0.75 * msd["current"] and lo >= -0.02
    L += ["", (f"Reuse check: {chk['same']} / {chk['n']} looks give identical text with and without the reuse." if chk else ""),
          "", f"Rule (EXPERIMENTS.md {tag.upper()}, fixed before): the reordered, reused prompt replaces K2 v3's if its median time per "
          "look is ≥ 25 % lower and the lower end of the per-video F1-at-3-s difference interval is ≥ −0.02.",
          f"- time {msd[new] / msd['current'] - 1:+.0%}, F1 {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), "
          f"p = {signflip(d):.3f}: {'met' if ok else 'not met'}"]
    Path(f"results/understanding/{tag}_prefix_cache.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "look":
        look(sys.argv[2], sys.argv[3])
    elif cmd == "check":
        check()
    elif cmd == "score190":
        from e185_hd_epic import videos
        score("e190", (("current", "K2 v3 (item list first)"), ("cached2", "instructions first, reused, format restated")),
              videos())
    else:
        score()
