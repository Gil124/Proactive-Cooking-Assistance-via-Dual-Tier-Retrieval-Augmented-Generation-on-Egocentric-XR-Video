"""E216: swapping the observer (k2/EXPERIMENTS.md E216). GPU, then CPU scoring.

The thesis claims K2 is the pipeline around the observer, not the model, so a person should be able to change the model
by its name. Here two observers at or below the 4B's compute, already benchmarked in E23 and already downloaded, run
K2's simplest look (E197: one 448 frame, a look every 2 s) and K2's proposed look (E204: two 320 frames 1 s apart + the
motion-verb definitions, a look every 2 s), with nothing changed but the model name:
Qwen3-VL 2B (older family, the fastest model level with the 4B in E23) and Gemma 4 E2B (another maker).
The instruction reuse (E189) is kept only where `check` shows it gives the same answers as reading the whole prompt
(it calls Qwen-specific position code; other models fall back to reading the whole prompt, which is slower but generic).
`check MODEL` → data/e185/e216_reuse_MODEL.json; `look MODEL ARM V [SECONDS]` → data/e185/e216_MODEL_ARM/V.jsonl;
`score` → results/understanding/e216_swap.md.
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
from e189_prefix_cache import MAXTOK, REORDERED2, Cached  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

MODELS = ("qwen3vl_2b_mlx4", "gemma4_e2b_mlx4")
ARMS = {"one": "one frame (E197 form)", "new": "two frames + definitions (E204 form)"}
ENDS = ("<|im_end|>", "<end_of_turn>", "<turn|>", "<|endoftext|>")
N_CHECK = 20


class Plug:
    """Cached's look for any mlx-vlm model: Qwen position code only if the model has it; generic stop tokens."""

    def stops(self):
        e = getattr(self.tok, "eos_token_ids", None)
        s = {self.tok.eos_token_id, *([e] if isinstance(e, int) else (e or []))}
        unk = getattr(self.tok, "unk_token_id", None)
        for x in ENDS:
            i = self.tok.convert_tokens_to_ids(x)
            if isinstance(i, int) and i != unk:
                s.add(i)
        return s - {None}

    def __call__(self, frame_rgb, question):
        from mlx_vlm.generate.ar import generate_step
        from mlx_vlm.models import cache as C
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.reuse and self.snap is None:
            self.prefix(img)
        i, pv, m, kw = self.inputs(self.template(question), img)
        lm = self.obs.model.language_model
        if self.reuse:
            c = [copy.deepcopy(x) for x in self.snap]
            if hasattr(lm, "get_rope_index"):
                pos, rd = lm.get_rope_index(i, kw.get("image_grid_thw"), None, m)
                kw = {**kw, "position_ids": pos, "rope_deltas": rd}
                for k, v in (("_rope_deltas", rd), ("_position_ids", pos)):
                    if hasattr(lm, k):
                        setattr(lm, k, v)
            ids, mask = i[:, self.L:], (m[:, self.L:] if m is not None else None)
        else:
            c, ids, mask = C.make_prompt_cache(lm), i, m
        stop, out = self.stops(), []
        for t, _ in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK, temperature=0.0, prompt_cache=c, **kw):
            t = int(t.item() if hasattr(t, "item") else t)
            if t in stop:
                break
            out.append(t)
        return self.tok.decode(out)


class One(Plug, Cached):
    pass


class Two(Plug, TwoFrames):
    pass


def observer(model, arm, reuse):
    from k2_bench.models import load_model
    obs = load_model(model, "mps")
    obs.prompt = DEFS if arm == "new" else REORDERED2
    obs._ask = (Two if arm == "new" else One)(obs, reuse=reuse)
    obs.reset()
    return obs


def frames(v, arm, seconds=None):
    """(t, frame, frame 1 s before) on E197 / E204's grid: a look at every even second."""
    from k2_bench.video import sample_frames
    prev = None
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        if arm == "new":
            f = cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        if round(t) % 2 == 0:
            yield t, f, (prev if prev is not None else f)
        prev = f


def run(obs, v, arm, seconds=None):
    rows = []
    for t, f, before in frames(v, arm, seconds):
        obs._ask.before = before
        obs.t_now = t
        t0 = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
    return rows


def check(model):
    """The first N_CHECK looks of the first dev video in the new form, with and without the reuse: same answers?"""
    v = videos()[0]
    res, obs = {}, None
    for reuse in (False, True):
        try:
            obs = observer(model, "new", reuse)
            res[reuse] = [r["text"].get("raw", "") for r in run(obs, v, "new", 2 * N_CHECK)]
        except Exception as e:  # noqa: BLE001  the reuse may not work for this model at all
            res[reuse] = None
            print(model, "reuse" if reuse else "plain", "failed:", repr(e)[:300], flush=True)
        obs = None
    same = (np.mean([a == b for a, b in zip(res[False], res[True])]) if res[False] and res[True] else 0.0)
    out = {"model": model, "same": float(same), "reuse": bool(same >= 0.95), "plain": res[False], "reused": res[True]}
    (OUT / f"e216_reuse_{model}.json").write_text(json.dumps(out, indent=1))
    print(model, f"reuse gives the same answer on {same:.0%} of {N_CHECK} looks:", "reuse" if out["reuse"] else "no reuse",
          flush=True)


def look(model, arm, v, seconds=None):
    out = OUT / (f"e216_{model}_{arm}" + ("" if seconds is None else "_smoke")) / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    reuse = json.loads((OUT / f"e216_reuse_{model}.json").read_text())["reuse"]
    rows = run(observer(model, arm, reuse), v, arm, seconds)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    ok = np.mean([bool(r["text"].get("action")) for r in rows])
    print(v, model, arm, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms, Action line on",
          f"{ok:.0%}", flush=True)


def score():
    from e196_min_event import entries
    from e200_skip_gap import kept
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    dirs = {("qwen35_4b_mlx4", "one"): "e189_cached2_2s", ("qwen35_4b_mlx4", "new"): "e204_defs"}
    dirs |= {(m, a): f"e216_{m}_{a}" for m in MODELS for a in ARMS}
    have = {k: d for k, d in dirs.items() if all((OUT / d / f"{v}.jsonl").exists() for v in V)}
    T = {v: json.loads(open(OUT / "e204_defs" / f"{v}.jsonl").readlines()[-1])["t"] for v in V}  # as E204
    S = sum(T.values()) + 2 * len(V)  # video time, as E214
    rng = np.random.default_rng(0)
    L = ["# E216: swapping the observer (39 dev videos, a look every 2 s; objective)", "",
         "GPU share = total look time ÷ total video time; the skip rule's share counts only the looks it keeps. "
         "The 4B rows are E197 and E204's runs.", "",
         "| Observer | look | reuse | s / look | Action line | GPU share | F1 3 s | above chance 1 s | above chance 3 s | "
         "skip rule: GPU share | skip rule: above chance 3 s |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    ex, verdict = {}, {}
    for (m, a), d in have.items():
        R = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], T[v], tau, rng) for v in V}
            ex[(m, a, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        share = sum(r["ms"] for v in V for r in R[v]) / 1000 / S
        sk = ""
        if a == "new":
            K, busy = {}, 0.0
            for v in V:
                z = dict(np.load(OUT / "signals" / f"{v}.npz")) | {"thumb": np.load(OUT / "signals_hand" / f"{v}.npz")["thumb"]}
                K[v] = set(kept(R[v], z, 4.0))
                busy += sum(r["ms"] for r in R[v] if r["t"] in K[v]) / 1000
            Es = {v: entries(R[v], K[v], 0.0) for v in V}
            rs = {v: excess(Es[v], acts[v], T[v], 3, rng) for v in V}
            ex[(m, "skip", 3)] = {v: rs[v][0] - rs[v][1] for v in V}
            sk = f"{busy / S:.0%} | {np.mean(list(ex[(m, 'skip', 3)].values())):.3f}"
        else:
            sk = " | "
        reuse = (json.loads((OUT / f"e216_reuse_{m}.json").read_text())["reuse"] if m in MODELS else True)
        L.append(f"| {m} | {ARMS[a]} | {'yes' if reuse else 'no'} | {np.median([r['ms'] for v in V for r in R[v]]) / 1000:.2f} | "
                 f"{np.mean([bool(r['text'].get('action')) for v in V for r in R[v]]):.0%} | {share:.0%} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(m, a, 1)].values())):.3f} | {np.mean(list(ex[(m, a, 3)].values())):.3f} | {sk} |")
    L += ["", "Per-video differences of F1 above chance (proposed look − simplest look, same observer):"]
    for m in ("qwen35_4b_mlx4", *MODELS):
        if (m, "one") in have and (m, "new") in have:
            for tau in (1, 3):
                d = [ex[(m, "new", tau)][v] - ex[(m, "one", tau)][v] for v in V]
                lo, hi = boot(d)
                L.append(f"- {m}, τ {tau} s: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f})")
                if tau == 3:
                    verdict[m] = lo > 0
    L += ["", "Rule (EXPERIMENTS.md E216, fixed before): K2's proposed look carries over to an observer if proposed − simplest "
          "at 3 s has an interval above 0; the observer is a working plug-in if it ran by name only and ≥ 90 % of its looks "
          "have an Action line."]
    for m in MODELS:
        if m in verdict:
            L.append(f"- {m}: carries over: {'met' if verdict[m] else 'not met'}")
    Path("results/understanding/e216_swap.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(a[1])
    elif a[0] == "look":
        look(a[1], a[2], a[3], float(a[4]) if len(a) > 4 else None)
    else:
        score()
