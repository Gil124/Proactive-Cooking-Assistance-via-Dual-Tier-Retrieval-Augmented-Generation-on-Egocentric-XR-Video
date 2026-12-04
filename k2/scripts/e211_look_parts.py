"""E211: where the proposed look's time goes (k2/EXPERIMENTS.md E211). No API; Mac (MLX). Diagnostic.

E188 split a K2 v3 look (reading 77 %, writing 18 %); since then the instructions are reused (E189 / E190) and a look
reads two 320 frames with the motion-verb definitions (E204). Here the 4B in E204's form on the first 40 looks (every
2 s) of the first 3 dev videos, each look split into: preparing the inputs (processor, template), the vision encoder
(timed inside, synchronised), reading the rest of the prompt (to the first answer token), and writing the answer
(answer tokens and seconds). Writes results/understanding/e211_look_parts.md.
Usage: uv run python scripts/e211_look_parts.py
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import SMALL, videos  # noqa: E402
from e189_prefix_cache import MAXTOK  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

N_VIDEOS, N_LOOKS = 3, 40


class Timed(TwoFrames):
    """TwoFrames with the look split into parts (same steps as Cached.__call__)."""

    parts = None

    def __call__(self, frame_rgb, question):
        import mlx.core as mx
        from mlx_vlm.generate.ar import generate_step
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.snap is None:
            self.prefix(img)
        t0 = time.perf_counter()
        i, pv, m, kw = self.inputs(self.template(question), img)
        mx.eval(pv)
        lm = self.obs.model.language_model
        c = [__import__("copy").deepcopy(x) for x in self.snap]
        pos, rd = lm.get_rope_index(i, kw.get("image_grid_thw"), None, m)
        kw = {**kw, "position_ids": pos, "rope_deltas": rd}
        for k, v in (("_rope_deltas", rd), ("_position_ids", pos)):
            if hasattr(lm, k):
                setattr(lm, k, v)
        ids, mask = i[:, self.L:], (m[:, self.L:] if m is not None else None)
        e = getattr(self.tok, "eos_token_ids", None)
        stop = {self.tok.eos_token_id, *([e] if isinstance(e, int) else (e or [])),
                self.tok.convert_tokens_to_ids("<|im_end|>")}
        VIS[0] = 0.0
        t1 = time.perf_counter()
        out, first = [], None
        for t, _ in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK, temperature=0.0, prompt_cache=c, **kw):
            t = int(t.item() if hasattr(t, "item") else t)
            if first is None:
                first = time.perf_counter()
            if t in stop:
                break
            out.append(t)
        t2 = time.perf_counter()
        self.parts = {"prep": t1 - t0, "vision": VIS[0], "read": first - t1 - VIS[0], "write": t2 - first,
                      "read_tokens": int(ids.shape[1]), "answer_tokens": len(out)}
        return self.tok.decode(out)


VIS = [0.0]


def main():
    import mlx.core as mx
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    obs = load_model("qwen35_4b_mlx4", "mps")
    vt = type(obs.model.vision_tower)
    call = vt.__call__

    def timed(self, *a, **k):
        t = time.perf_counter()
        r = call(self, *a, **k)
        mx.eval(r)
        VIS[0] += time.perf_counter() - t
        return r

    vt.__call__ = timed
    obs.prompt = DEFS
    obs._ask = ask = Timed(obs)
    rows = []
    small = lambda f: cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)  # noqa: E731
    for v in videos()[:N_VIDEOS]:
        obs.reset()
        prev, n = None, 0
        for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=2 * N_LOOKS):
            f = small(f)
            if round(t) % 2 == 0:
                ask.before = prev if prev is not None else f
                obs.t_now = t
                t0 = time.perf_counter()
                obs.observe(f)
                if n:  # the first look also computes the reused prefix
                    rows.append({"video": v, "t": t, "wall": time.perf_counter() - t0, **ask.parts})
                n += 1
            prev = f
        print(v, "done", flush=True)
    Path("data/e185/e211_parts.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    med = {k: float(np.median([r[k] for r in rows])) for k in rows[0] if k not in ("video", "t")}
    sh = lambda k: f"{med[k]:.2f} s ({100 * med[k] / med['wall']:.0f} %)"  # noqa: E731
    other = med["wall"] - sum(med[k] for k in ("prep", "vision", "read", "write"))
    L = ["# E211: where the proposed look's time goes (4B, E204's form, 3 dev videos × 40 looks; objective, diagnostic)", "",
         f"Medians over {len(rows)} looks; shares of the median look ({med['wall']:.2f} s).", "",
         "| Part | time (share) |", "|---|---|",
         f"| preparing the inputs (resize, processor, template) | {sh('prep')} |",
         f"| vision encoder (two 320 frames) | {sh('vision')} |",
         f"| reading the rest of the prompt ({med['read_tokens']:.0f} tokens after the reused instructions) | {sh('read')} |",
         f"| writing the answer ({med['answer_tokens']:.0f} tokens, {med['answer_tokens'] / med['write']:.0f} per s) | {sh('write')} |",
         f"| the rest (item list, parsing, Python) | {other:.2f} s |", "",
         "Rule (EXPERIMENTS.md E211, fixed before): the next less-compute test targets the largest part: writing → "
         "lossless speculative decoding or a shorter answer; vision → reusing a frame's encoding across looks; reading → "
         "fewer tokens read (shorter item list or fewer image tokens).",
         f"- largest part: {max(('vision', 'read', 'write'), key=lambda k: med[k])}"]
    Path("results/understanding/e211_look_parts.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
