"""E212: the 4B writes its answer with its own multi-token-prediction head (k2/EXPERIMENTS.md E212). No API; Mac (MLX).

E211: writing the answer is 37 % of the proposed look (23 tokens at 38 per s). Qwen3.5 ships a multi-token-prediction
(MTP) layer that drafts the next tokens; the 4B checks them in one pass and keeps those it would have written itself, so
at temperature 0 the answer should be the same, only faster. The MTP layer comes from the original checkpoint
(`python -m mlx_vlm.split_mtp --model Qwen/Qwen3.5-4B --output data/models/qwen35_4b_mtp`); the 4-bit observer is
unchanged. Each look is answered both ways from the same inputs and reused instructions (order alternating), and the
plain answer feeds the item list, so both see what K2 would see.
`run [N_VIDEOS] [SECONDS]` → data/e185/e212_mtp.jsonl; `score` → results/understanding/e212_mtp.md.
"""
import copy
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, SMALL, boot, videos  # noqa: E402
from e189_prefix_cache import MAXTOK  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

DRAFTER = "data/models/qwen35_4b_mtp"
ROWS = OUT / "e212_mtp.jsonl"


class Both(TwoFrames):
    """TwoFrames answering each look plainly and with the MTP drafter; returns the plain answer."""

    draft = kind = None
    k = 0
    rec = None

    def answer(self, i, pv, m, kw, draft):
        import mlx.core as mx
        from mlx_vlm.generate.ar import generate_step
        lm = self.obs.model.language_model
        c = [copy.deepcopy(x) for x in self.snap]
        pos, rd = lm.get_rope_index(i, kw.get("image_grid_thw"), None, m)
        kw = {**kw, "position_ids": pos, "rope_deltas": rd}
        for k, v in (("_rope_deltas", rd), ("_position_ids", pos)):
            if hasattr(lm, k):
                setattr(lm, k, v)
        ids, mask = i[:, self.L:], (m[:, self.L:] if m is not None else None)
        e = getattr(self.tok, "eos_token_ids", None)
        stop = {self.tok.eos_token_id, *([e] if isinstance(e, int) else (e or [])),
                self.tok.convert_tokens_to_ids("<|im_end|>")}
        extra = {"draft_model": self.draft, "draft_kind": self.kind} if draft else {}
        mx.synchronize()
        t0 = time.perf_counter()
        out = []
        for t, _ in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK, temperature=0.0, prompt_cache=c,
                                  **kw, **extra):
            t = int(t.item() if hasattr(t, "item") else t)
            if t in stop:
                break
            out.append(t)
        return self.tok.decode(out), time.perf_counter() - t0

    def __call__(self, frame_rgb, question):
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.snap is None:
            self.prefix(img)
        i, pv, m, kw = self.inputs(self.template(question), img)
        r = {}
        for draft in ((False, True) if self.k % 2 == 0 else (True, False)):
            r["mtp" if draft else "plain"] = self.answer(i, pv, m, dict(kw), draft)
        self.k += 1
        self.rec = {"plain": r["plain"][0], "mtp": r["mtp"][0], "s_plain": r["plain"][1], "s_mtp": r["mtp"][1]}
        return r["plain"][0]


def run(n_videos=6, seconds=300.0):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    from mlx_vlm.speculative.drafters import load_drafter
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = DEFS
    obs._ask = ask = Both(obs)
    ask.draft, ask.kind = load_drafter(DRAFTER)
    print("drafter kind", ask.kind, flush=True)
    rows = []
    small = lambda f: cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)  # noqa: E731
    for v in videos()[:n_videos]:
        obs.reset()
        prev, n = None, 0
        for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
            f = small(f)
            if round(t) % 2 == 0:
                ask.before = prev if prev is not None else f
                obs.t_now = t
                obs.observe(f)
                if n:  # the first look also computes the reused instructions
                    rows.append({"video": v, "t": t, **ask.rec})
                n += 1
            prev = f
        same = np.mean([r["plain"] == r["mtp"] for r in rows if r["video"] == v])
        print(v, n, "looks, same answer", f"{same:.1%}", flush=True)
    ROWS.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def score():
    rows = [json.loads(x) for x in open(ROWS)]
    same = np.mean([r["plain"] == r["mtp"] for r in rows])
    sp, sm = np.median([r["s_plain"] for r in rows]), np.median([r["s_mtp"] for r in rows])
    by = {}
    for r in rows:
        by.setdefault(r["video"], []).append(1 - r["s_mtp"] / r["s_plain"])
    saved = [float(np.median(x)) for x in by.values()]
    lo, hi = boot(saved)
    L = [f"# E212: the 4B writing with its own MTP head ({len(by)} dev videos, first 300 s, {len(rows)} looks; objective)", "",
         "| | plain | with the MTP head |", "|---|---|---|",
         f"| reading + writing, median s | {sp:.2f} | {sm:.2f} |", "",
         f"- Same answer, character for character: {same:.1%} of looks.",
         f"- Time saved on reading + writing (per-video medians): {np.mean(saved):.1%} ({lo:.1%} … {hi:.1%}).",
         "- The image preparation (about 0.01 s) is the same for both and left out.", "",
         "Rule (EXPERIMENTS.md E212, fixed before): the MTP head is proposed as a pure speed change if ≥ 99 % of answers are "
         "the same and the time saved has a lower end ≥ 10 %: " +
         ("met" if same >= 0.99 and lo >= 0.10 else "not met") + "."]
    diff = [r for r in rows if r["plain"] != r["mtp"]][:5]
    if diff:
        L += ["", "First differing answers (plain → MTP):"] + [f"- {r['video']} {r['t']:.0f} s: {r['plain']!r} → {r['mtp']!r}"
                                                               for r in diff]
    Path("results/understanding/e212_mtp.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(*(int(sys.argv[2]),) if len(sys.argv) > 2 else (), *(float(sys.argv[3]),) if len(sys.argv) > 3 else ())
    else:
        score()
