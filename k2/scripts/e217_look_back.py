"""E217: after skipped looks, compare now with the last look, not with 1 s ago (k2/EXPERIMENTS.md E217). GPU, then CPU.

E214: E200's skip rule keeps the proposed look's score with 70 % of the looks. But a look after a skip still sees only
"1 s ago" and "now", so a take or put during the skipped seconds can fall between looks. Research systems keep a buffer
and look back (ReKV, StreamBridge); K2's live loop already keeps recent frames. Here the 4B looks only at the skip
rule's kept looks on E204's grid (frozen rule, G 4 s), in E204's form, in two arms that differ only in the earlier
image: `ago1` the frame 1 s before (as now) and `back` the frame of the previous kept look (2 to 4 s before). Both
prompts say "a moment ago" instead of "1 second ago", so the text is the same in both arms.
`look ARM V [SECONDS]` → data/e185/e217_ARM/V.jsonl; `score` → results/understanding/e217_look_back.md.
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
from e200_skip_gap import kept  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

ARMS = {"ago1": "earlier image 1 s before (as now)", "back": "earlier image from the previous kept look"}
MOMENT = DEFS.replace("the view 1 second ago", "the view a moment ago", 1).replace("The view 1 second ago:",
                                                                                     "The view a moment ago:", 1)
assert MOMENT.count("a moment ago") == 2 and "1 second" not in MOMENT


def keep_times(v):
    R = [json.loads(x) for x in open(OUT / "e204_defs" / f"{v}.jsonl")]
    z = dict(np.load(OUT / "signals" / f"{v}.npz")) | {"thumb": np.load(OUT / "signals_hand" / f"{v}.npz")["thumb"]}
    return set(kept(R, z, 4.0))


def look(arm, v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (f"e217_{arm}" + ("" if seconds is None else "_smoke")) / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    K = keep_times(v)
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.prompt = MOMENT
    obs._ask = ask = TwoFrames(obs)
    obs.reset()
    rows, prev, last = [], None, None
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        if round(t) % 2 == 0 and t in K:
            before = last if arm == "back" else prev
            ask.before = before if before is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
            last = f
        prev = f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, arm, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    T = {v: json.loads(open(OUT / "e204_defs" / f"{v}.jsonl").readlines()[-1])["t"] for v in V}
    rng = np.random.default_rng(0)
    L = ["# E217: after skipped looks, the earlier image from the last look (4B, skip rule's looks, 39 dev videos; objective)",
         "", "| Arm | looks | s / look | F1 3 s | above chance 1 s | above chance 3 s | take named during take | "
         "put named during put |", "|---|---|---|---|---|---|---|---|"]
    ex = {}
    for arm, name in ARMS.items():
        R = {v: [json.loads(x) for x in open(OUT / f"e217_{arm}" / f"{v}.jsonl")] for v in V}
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], T[v], tau, rng) for v in V}
            ex[(arm, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        k = {0: [0, 0], 1: [0, 0]}
        for v in V:
            for r in R[v]:
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under and under[-1]["c"] in (0, 1):
                    k[under[-1]["c"]][0] += under[-1]["c"] in verb_class(r["text"].get("action", ""))
                    k[under[-1]["c"]][1] += 1
        L.append(f"| {name} | {sum(len(R[v]) for v in V)} | {np.median([r['ms'] for v in V for r in R[v]]) / 1000:.2f} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(arm, 1)].values())):.3f} | {np.mean(list(ex[(arm, 3)].values())):.3f} | "
                 f"{k[0][0] / max(1, k[0][1]):.1%} | {k[1][0] / max(1, k[1][1]):.1%} |")
    L += ["", "Per-video differences of F1 above chance (look back − 1 s before):"]
    lo3 = None
    for tau in (1, 3):
        d = [ex[("back", tau)][v] - ex[("ago1", tau)][v] for v in V]
        lo, hi = boot(d)
        lo3 = lo if tau == 3 else lo3
        L.append(f"- τ {tau} s: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f})")
    L += ["", "Rule (EXPERIMENTS.md E217, fixed before): looking back is proposed if look back − 1 s before at 3 s has an "
          f"interval above 0: {'met' if lo3 > 0 else 'not met'}."]
    Path("results/understanding/e217_look_back.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else None)
    else:
        score()
