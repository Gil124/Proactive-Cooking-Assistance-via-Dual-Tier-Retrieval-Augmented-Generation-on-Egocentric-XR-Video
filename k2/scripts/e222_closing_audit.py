"""E222: closing audit of the observer-bottleneck programme (k2/EXPERIMENTS.md E222). CPU, plus one GPU arm.

(a) `audit RUN`: E201's stage-by-stage audit of a run's looks (schedule / observer / memory / hit at 3 s).
(b) `look9b V [SECONDS]`: Qwen3.5 9B (4-bit MLX) in the same form as the best run (default E204's: two 320 frames 1 s
    apart + the motion-verb definitions, a look every 2 s) → data/e185/e222_9b/V.jsonl, first N9 dev videos.
(c) `ceiling RUN`: the same looks with a perfect verb: at each look the narrated action under it (its class's observer
    verb; "other" when none), the object kept from the observer's own answer, through the same memory and scoring.
    Bounds what any observer could reach with K2's schedule and memory.
`score RUN` → results/understanding/e222_closing_audit.md: (a) for RUN; the 4B (RUN) vs the 9B on the first N9 videos;
(c) − RUN, with per-video intervals.
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, VMAP, boot, f1, match, verb_class, videos  # noqa: E402

TAU, N9 = 3.0, 10
WORD = {next(iter(c)): w for w, c in VMAP.items() if w not in ("whisking", "adding")} | {46: "adding", 42: "adding", 5: "putting"}


def acts_for(V):
    from k2_bench.datasets import hd_epic
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    return {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}


def rows(run, V):
    return {v: [json.loads(x) for x in open(OUT / run / f"{v}.jsonl")] for v in V}


def perfect(R, acts):
    """The looks with the narrated verb under each look; the observer's object kept."""
    out = []
    for r in R:
        under = [a for a in acts if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
        a = r["text"].get("action", "")
        obj = " ".join(a.split(" ")[1:]) if a else ""
        w = WORD.get(under[-1]["c"], "other") if under else "other"
        out.append({**r, "text": {**r["text"], "action": f"{w} {obj}".strip()}})
    return out


def stages(R, acts, ents):
    E = [(e["t_start"], verb_class(e["text"])) for e in ents]
    E = [(t, c) for t, c in E if c]
    looks = [(r["t"], verb_class(r["text"].get("action", ""))) for r in R if r["text"].get("action")]
    fate = Counter()
    for a in acts:
        near = [c for t, c in looks if abs(t - a["t"]) <= TAU]
        if any(abs(t - a["t"]) <= TAU and a["c"] in c for t, c in E):
            fate["hit"] += 1
        elif not near:
            fate["schedule"] += 1
        elif not any(a["c"] in c for c in near):
            fate["observer"] += 1
        else:
            fate["memory"] += 1
    return fate


def look9b(v, seconds=None):
    from e203_two_frames import SIDE, TwoFrames
    from e204_verb_defs import DEFS
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / ("e222_9b" if seconds is None else "e222_9b_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_9b_mlx4", "mps")
    obs.prompt = DEFS
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    R, prev = [], None
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        if round(t) % 2 == 0:
            ask.before = prev if prev is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            R.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
        prev = f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in R) + "\n")
    print(v, len(R), "looks, median", round(np.median([r["ms"] for r in R])), "ms", flush=True)


def score(run):
    from e196_min_event import entries
    from e202_chance import excess
    V = videos()
    acts = acts_for(V)
    R = rows(run, V)
    T = {v: R[v][-1]["t"] for v in V}
    rng = np.random.default_rng(0)

    def above(RR, vs):
        E = {v: entries(RR[v], {r["t"] for r in RR[v]}, 0.0) for v in vs}
        rs = {v: excess(E[v], acts[v], T[v], TAU, rng) for v in vs}
        return E, {v: rs[v][0] - rs[v][1] for v in vs}

    E, ex = above(R, V)
    P = {v: perfect(R[v], acts[v]) for v in V}
    Ep, exp_ = above(P, V)
    n = sum(len(acts[v]) for v in V)
    fa = sum((stages(R[v], acts[v], E[v]) for v in V), Counter())
    fp = sum((stages(P[v], acts[v], Ep[v]) for v in V), Counter())
    L = [f"# E222: closing audit of the observer-bottleneck programme (run {run}, 39 dev videos, τ 3 s; objective)", "",
         "| Stage that loses an action | best form | perfect verbs at the same looks |", "|---|---|---|"]
    L += [f"| {k} | {fa[k] / n:.1%} | {fp[k] / n:.1%} |" for k in ("schedule", "observer", "memory", "hit")]
    d = [exp_[v] - ex[v] for v in V]
    lo, hi = boot(d)
    L += ["", f"F1 at 3 s: best form {f1(*np.sum([match(E[v], acts[v], TAU)[:4] for v in V], 0)):.3f}, perfect verbs "
          f"{f1(*np.sum([match(Ep[v], acts[v], TAU)[:4] for v in V], 0)):.3f}.",
          f"Above chance at 3 s: best form {np.mean(list(ex.values())):.3f}, perfect verbs {np.mean(list(exp_.values())):.3f}; "
          f"perfect − best {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}).",
          f"Left in schedule + memory with perfect verbs: {(fp['schedule'] + fp['memory']) / n:.1%} of actions; "
          f"the observer's share in the best form: {fa['observer'] / n:.1%}."]
    V9 = [v for v in V[:N9] if (OUT / "e222_9b" / f"{v}.jsonl").exists()]
    if V9:
        R9 = rows("e222_9b", V9)
        E9, ex9 = above(R9, V9)
        d9 = [ex9[v] - ex[v] for v in V9]
        l9, h9 = boot(d9)
        tp = {}
        for name, RR in (("4B", R), ("9B", R9)):
            k = {0: [0, 0], 1: [0, 0]}
            for v in V9:
                for r in RR[v]:
                    under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                    if under and under[-1]["c"] in (0, 1):
                        k[under[-1]["c"]][0] += under[-1]["c"] in verb_class(r["text"].get("action", ""))
                        k[under[-1]["c"]][1] += 1
            tp[name] = (k[0][0] / max(1, k[0][1]), k[1][0] / max(1, k[1][1]))
        ms9 = np.median([r["ms"] for v in V9 for r in R9[v]]) / 1000
        L += ["", f"## The 9B in the same form ({len(V9)} videos)", "",
              f"Above chance at 3 s: 4B {np.mean([ex[v] for v in V9]):.3f}, 9B {np.mean(list(ex9.values())):.3f}; "
              f"9B − 4B {np.mean(d9):+.3f} ({l9:+.3f} … {h9:+.3f}). 9B look {ms9:.2f} s.",
              f"Take / put named during them: 4B {tp['4B'][0]:.1%} / {tp['4B'][1]:.1%}, 9B {tp['9B'][0]:.1%} / {tp['9B'][1]:.1%}."]
    L += ["", "Reading (EXPERIMENTS.md E222, fixed before): the observer is the biggest bottleneck if perfect − best is larger "
          "than every loss left in schedule and memory; it is model-bound if the 9B's take / put gain is larger than the last met "
          "pipeline fix's gain."]
    Path("results/understanding/e222_closing_audit.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "look9b":
        look9b(a[1], float(a[2]) if len(a) > 2 else None)
    else:
        score(a[1])
