"""E94: does the live observer lose `now` because of the frame it sees? (k2/EXPERIMENTS.md E94). No API; Mac (MLX).

observe ARM V...: replay K2 v3's observer (Qwen3.5 4B MLX, food_any) at the live prototype's own note times
(data/e62/{v}_deg_3h_trig32.jsonl, E93), in the same order, fresh registry per video, not paced.
  raw:  the 1 fps frame the live observer saw (time t);
  gate: the latest frame at or before t that passed the dense run's settle gate (dev38_clean `forwarded`), if within
        4 s; else the raw frame.
Writes data/e62/{v}_e94{ARM}.jsonl (the live per-second steps + the replayed notes) for e75_live_memory.py (E75_SRC).
compare: e94_gate vs e94_raw, e94_raw vs e93_live (does the replay reproduce live?), e94_gate vs e70_trig_step; as E93
(one question per call, `when` from the "never unknown" read; paired video bootstrap, 10,000 resamples, seed 0).
Writes results/understanding/e94_compare.md.
Usage: uv run python scripts/e94_frames.py observe raw|gate V... | compare
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
WINDOW = 4.0
RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def observe(arm, vids):
    os.environ["K2_OBSERVE"] = "food_any"
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    obs = load_model("qwen35_4b_mlx4", "mps")
    for v in vids:
        lines = [json.loads(x) for x in open(f"data/e62/{v}_deg_3h_trig32.jsonl")]
        secs = [r for r in lines if "note" not in r]
        live = sorted((r["note"] for r in lines if "note" in r), key=lambda n: n["t"])
        if arm == "sharp":  # E97
            want, frames = sharpest(captaincook4d.video_path(v), [n["t"] for n in live], sample_frames)
            arm_notes(obs, v, arm, secs, live, want, frames)
            continue
        gated = np.array([r["t"] for r in map(json.loads, open(RUNS / "dev38_clean" / M / f"{v}.jsonl")) if r["forwarded"]])
        want = []
        for n in live:
            g = gated[gated <= n["t"] + 1e-6]
            use = g[-1] if arm == "gate" and len(g) and n["t"] - g[-1] <= WINDOW else n["t"]
            want.append(float(use))
        need = sorted(set(want))
        frames, k = {}, 0
        for t, f in sample_frames(captaincook4d.video_path(v), 4.0, max(need) + 1.0):  # the dense run's 4 fps grid
            while k < len(need) and t >= need[k] - 0.13:
                frames[need[k]] = f
                k += 1
            if k == len(need):
                break
        obs.reset()
        notes = []
        for n, use in zip(live, want):
            obs.t_now = n["t"]
            o = obs.observe(frames[use])
            notes.append({"t": n["t"], "frame_t": use, "text": getattr(o, "text", None) or str(o)})
        with open(f"data/e62/{v}_e94{arm}.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in secs)
            fh.writelines(json.dumps({"note": n}, default=str) + "\n" for n in notes)
        moved = np.array([n["t"] - u for n, u in zip(live, want)])
        print(v, arm, len(notes), "notes; frame moved back: median", float(np.median(moved)), "s; moved", int((moved > 0).sum()), flush=True)


def sharpest(path, times, sample_frames):
    """E97: per note time t, the 4 fps frame in [t − WINDOW, t] with the highest variance of the Laplacian (grey)."""
    import cv2

    best, k = {}, 0
    for ft, f in sample_frames(path, 4.0, max(times) + 1.0):
        for j, t in enumerate(times):  # windows overlap when notes are < 4 s apart
            if t - WINDOW - 0.13 <= ft <= t + 0.13:
                s = cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()
                if j not in best or s > best[j][0]:
                    best[j] = (s, ft, f)
    want = [float(best[j][1]) for j in range(len(times))]
    return want, {float(best[j][1]): best[j][2] for j in range(len(times))}


def arm_notes(obs, v, arm, secs, live, want, frames):
    """Observe at each live note time on the chosen frame and write data/e62/{v}_e94{arm}.jsonl (as the gate / raw arms)."""
    obs.reset()
    notes = []
    for n, use in zip(live, want):
        obs.t_now = n["t"]
        o = obs.observe(frames[use])
        notes.append({"t": n["t"], "frame_t": use, "text": getattr(o, "text", None) or str(o)})
    with open(f"data/e62/{v}_e94{arm}.jsonl", "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in secs)
        fh.writelines(json.dumps({"note": n}, default=str) + "\n" for n in notes)
    moved = np.array([n["t"] - u for n, u in zip(live, want)])
    print(v, arm, len(notes), "notes; frame moved back: median", float(np.median(moved)), "s; moved", int((moved > 0.13).sum()), flush=True)


def compare():
    from e73_paired import score
    from e93_compare import merged
    from k2_bench.understanding import questions, summarise

    vids = json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"]
    qs = [q for q in questions("dev") if q["video"] in vids]
    runs = ("e94_gate", "e94_raw", "e93_live", "e70_trig_step")
    res = {r: {v: merged(r, v) for v in vids} for r in runs}
    keys = ("understanding", "now", "when_10s", "order", "presence", "error")
    L = ["# E94 — live observer's frame: raw latest frame vs the settle gate's frame (replayed at live's note times)", "",
         f"{len(vids)} videos ({len(qs)} questions); 9B reader, one question per call, `when` with \"never unknown\". "
         "`now` is judged by the 9B (model-judged); the rest is objective.", "",
         "| Memory | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    full = {}
    for r in runs:
        full[r] = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(full[r][k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) | excludes 0 |", "|---|---|---|---|---|"]
    out = {}
    for a, b in (("e94_gate", "e94_raw"), ("e94_raw", "e93_live"), ("e94_gate", "e70_trig_step")):
        for key in ("understanding", "now"):
            def sc(r, p):
                return score(qs, res[r], p) if key == "understanding" else _now(qs, res[r], p, summarise)
            d =np.array([sc(a, p) - sc(b, p) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            diff = (full[a][key] or 0) - (full[b][key] or 0)
            out[a, b, key] = (diff, lo, hi)
            L.append(f"| {a} − {b} | {key} | {diff * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    d, lo, hi = out["e94_gate", "e94_raw", "now"]
    du, lou, hiu = out["e94_gate", "e94_raw", "understanding"]
    L += ["", f"Rule (EXPERIMENTS.md E94, fixed before): (i) the frame explains live's `now` loss if gate − raw on `now` ≥ +4 "
          f"points with the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f}); "
          f"(ii) adopt the gate's frame in the prototype if gate − raw on understanding > 0 with the interval excluding 0: "
          f"{'met' if du > 0 and lou > 0 else 'not met'} ({du * 100:+.1f}, {lou * 100:+.1f} … {hiu * 100:+.1f}). "
          "Control: raw − e93_live (the replay reproduces live if near 0)."]
    Path("results/understanding/e94_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def _now(q1, res, pick, summarise):
    rq, rr = [], {}
    for k, v in enumerate(pick):
        key = f"{v}#{k}"
        rr[key] = {"answers": {f"{key}|{q}": a for q, a in res[v]["answers"].items()},
                   "judged": {f"{key}|{q}": j for q, j in res[v]["judged"].items()}}
        rq += [{**q, "video": key, "qid": f"{key}|{q['qid']}"} for q in q1 if q["video"] == v]
    return summarise(rq, rr)["now"] or 0.0


if __name__ == "__main__":
    observe(sys.argv[2], sys.argv[3:]) if sys.argv[1] == "observe" else compare()
