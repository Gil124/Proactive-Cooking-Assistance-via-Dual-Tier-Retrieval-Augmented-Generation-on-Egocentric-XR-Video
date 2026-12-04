"""E213: a cascade: the 2B looks first, the 4B only when the 2B is unsure (k2/EXPERIMENTS.md E213). GPU, then CPU.

E209: the 2B alone scores lower than the 4B. E211: reading the prompt is half of a look, so lighter looks need a smaller
model, not a shorter answer. Here the 2B runs in E204's form on E204's grid (two 320 frames 1 s apart, the
definitions, the instructions reused, a look every 2 s) and keeps the probability of every answer token. Its confidence
in a look is the lowest token probability on the Action line. The cascade is then simulated on the same looks: in each
video the least confident fraction q of the 2B's looks take the 4B's answer from E204 at the same time instead.
`look V [SECONDS]` → data/e185/e213_2b_grid/V.jsonl; `score` → results/understanding/e213_cascade.md.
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
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, videos  # noqa: E402
from e189_prefix_cache import MAXTOK  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

RUN, BIG = "e213_2b_grid", "e204_defs"
QS = (0.2, 0.3, 0.5)


class Probs(TwoFrames):
    """TwoFrames keeping each answer token with its log probability (temperature 0, as Cached)."""

    toks = None

    def __call__(self, frame_rgb, question):
        from mlx_vlm.generate.ar import generate_step
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.snap is None:
            self.prefix(img)
        i, pv, m, kw = self.inputs(self.template(question), img)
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
        out, self.toks = [], []
        for t, lp in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK, temperature=0.0, prompt_cache=c, **kw):
            t = int(t.item() if hasattr(t, "item") else t)
            if t in stop:
                break
            out.append(t)
            self.toks.append([self.tok.decode([t]), round(float(lp.reshape(-1)[t]), 4)])
        return self.tok.decode(out)


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUN if seconds is None else RUN + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_2b_mlx4", "mps")
    obs.prompt = DEFS
    obs._ask = ask = Probs(obs)
    obs.reset()
    rows, prev = [], None
    small = lambda f: cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)  # noqa: E731
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = small(f)
        if round(t) % 2 == 0:  # E204's grid
            ask.before = prev if prev is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {}), "toks": ask.toks})
        prev = f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def confidence(toks):
    """Lowest token log probability on the Action line (−inf if there is none: always unsure)."""
    text = "".join(x for x, _ in toks)
    a = text.find("Action:")
    if a < 0:
        return -np.inf
    a += len("Action:")
    b = text.find("\n", a + len(text[a:]) - len(text[a:].lstrip()))
    b = len(text) if b < 0 else b
    lps, pos = [], 0
    for x, lp in toks:
        if pos < b and pos + len(x) > a and x.strip():
            lps.append(lp)
        pos += len(x)
    return min(lps) if lps else -np.inf


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    S = {v: [json.loads(x) for x in open(OUT / RUN / f"{v}.jsonl")] for v in V}
    B = {v: {r["t"]: r for r in map(json.loads, open(OUT / BIG / f"{v}.jsonl"))} for v in V}
    ms2 = np.median([r["ms"] for v in V for r in S[v]]) / 1000
    ms4 = np.median([r["ms"] for v in V for r in B[v].values()]) / 1000
    rng = np.random.default_rng(0)

    def cascade(v, q, pick):
        rows = [dict(r) for r in S[v] if r["t"] in B[v]]
        n = int(round(q * len(rows)))
        order = pick(rows)
        for k in order[:n]:
            rows[k] = {**rows[k], "text": B[v][rows[k]["t"]]["text"]}
        return rows

    by_conf = lambda rows: list(np.argsort([confidence(r["toks"]) for r in rows], kind="stable"))  # noqa: E731
    by_rand = lambda rows: list(np.random.default_rng(len(rows)).permutation(len(rows)))  # noqa: E731
    arms = {"4B alone (E204)": (lambda v: list(B[v].values()), 1.0),
            "2B alone": (lambda v: S[v], ms2 / ms4)}
    for q in QS:
        arms[f"cascade, 4B on the least sure {q:.0%}"] = (lambda v, q=q: cascade(v, q, by_conf), (ms2 + q * ms4) / ms4)
    arms["cascade, 4B on a random 30 % (control)"] = (lambda v: cascade(v, 0.3, by_rand), (ms2 + 0.3 * ms4) / ms4)
    L = ["# E213: the 2B first, the 4B when the 2B is unsure (39 dev videos, E204's grid, a look every 2 s; objective)", "",
         f"2B look {ms2:.2f} s, 4B look {ms4:.2f} s (E204). Compute is the GPU time per look against the 4B alone; the 4B "
         "answers are E204's at the same times (their item lists come from E204's own run: disclosed).", "",
         "| Arm | compute vs 4B | F1 3 s | above chance 1 s | above chance 3 s |", "|---|---|---|---|---|"]
    ex = {}
    for name, (get, comp) in arms.items():
        R = {v: get(v) for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], R[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        L.append(f"| {name} | {comp:.0%} | {f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} |")
    base = "4B alone (E204)"
    L += ["", "Per-video differences of F1 above chance at 3 s against the 4B alone:"]
    lo = {}
    for name in list(arms)[1:]:
        d = [ex[(name, 3)][v] - ex[(base, 3)][v] for v in V]
        lo[name] = boot(d)
        L.append(f"- {name}: {np.mean(d):+.3f} ({lo[name][0]:+.3f} … {lo[name][1]:+.3f})")
    main = "cascade, 4B on the least sure 30%"
    comp = arms[main][1]
    d = [ex[(main, 3)][v] - ex[("cascade, 4B on a random 30 % (control)", 3)][v] for v in V]
    cl, ch = boot(d)
    L += [f"- least sure 30 % − random 30 %: {np.mean(d):+.3f} ({cl:+.3f} … {ch:+.3f})", "",
          "Rule (EXPERIMENTS.md E213, fixed before): the cascade with the 4B on the least sure 30 % is proposed if its compute "
          f"is ≤ 85 % of the 4B's ({comp:.0%}) and the lower end of cascade − 4B at 3 s is ≥ −0.02 ({lo[main][0]:+.3f}): "
          + ("met" if comp <= 0.85 and lo[main][0] >= -0.02 else "not met") + "."]
    Path("results/understanding/e213_cascade.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        score()
