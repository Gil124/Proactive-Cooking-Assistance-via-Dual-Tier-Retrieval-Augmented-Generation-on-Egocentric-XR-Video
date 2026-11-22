"""E101: does the live observer lose `now` because of its running context (registry)? (k2/EXPERIMENTS.md E101). No API.

observe V...: as E94's raw arm (K2 v3's observer, Qwen3.5 4B MLX, food_any, at the live prototype's own note times on the
1 fps frame live saw, fresh registry per video, not paced), but before each live note the registry is brought up to the
dense run's state: every `thing` the dense run (dev38_clean) wrote since the previous live note is fed to
`Registry.update` at its own time. No extra VLM calls; only the registry differs from `e94_raw`.
Writes data/e62/{v}_e101ctx.jsonl for e75_live_memory.py (E75_SRC=_e101ctx).
compare: e101_ctx vs e94_raw (primary), e101_ctx vs e70_trig_step; as E94. Writes results/understanding/e101_compare.md.
Usage: uv run python scripts/e101_context.py observe V... | compare
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def observe(vids):
    os.environ["K2_OBSERVE"] = "food_any"
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    obs = load_model("qwen35_4b_mlx4", "mps")
    for v in vids:
        lines = [json.loads(x) for x in open(f"data/e62/{v}_deg_3h_trig32.jsonl")]
        secs = [r for r in lines if "note" not in r]
        live = sorted((r["note"] for r in lines if "note" in r), key=lambda n: n["t"])
        dense = [(r["t"], r["obs"]["text"].get("thing", "")) for r in map(json.loads, open(RUNS / "dev38_clean" / M / f"{v}.jsonl"))
                 if r.get("called") and isinstance(r.get("obs", {}).get("text"), dict)]
        need = sorted({n["t"] for n in live})
        frames, k = {}, 0
        for t, f in sample_frames(captaincook4d.video_path(v), 4.0, max(need) + 1.0):  # as E94's raw arm
            while k < len(need) and t >= need[k] - 0.13:
                frames[need[k]] = f
                k += 1
            if k == len(need):
                break
        obs.reset()
        notes, d, fed = [], 0, 0
        for n in live:
            while d < len(dense) and dense[d][0] < n["t"] - 1e-6:
                obs.registry.update(dense[d][0], dense[d][1])
                d, fed = d + 1, fed + 1
            obs.t_now = n["t"]
            o = obs.observe(frames[n["t"]])
            notes.append({"t": n["t"], "frame_t": n["t"], "text": getattr(o, "text", None) or str(o)})
        with open(f"data/e62/{v}_e101ctx.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in secs)
            fh.writelines(json.dumps({"note": n}, default=str) + "\n" for n in notes)
        print(v, "ctx", len(notes), "notes;", fed, "dense registry updates", flush=True)


def compare():
    from e73_paired import score
    from e93_compare import merged
    from e94_frames import _now
    from k2_bench.understanding import questions, summarise

    vids = json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"]
    qs = [q for q in questions("dev") if q["video"] in vids]
    runs = ("e101_ctx", "e94_raw", "e70_trig_step")
    res = {r: {v: merged(r, v) for v in vids} for r in runs}
    keys = ("understanding", "now", "when_10s", "order", "presence", "error")
    L = ["# E101 — live observer's running context: its own registry vs the dense run's (replayed at live's note times)", "",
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
    for a, b in (("e101_ctx", "e94_raw"), ("e101_ctx", "e70_trig_step")):
        for key in ("understanding", "now"):
            def sc(r, p):
                return score(qs, res[r], p) if key == "understanding" else _now(qs, res[r], p, summarise)
            d = np.array([sc(a, p) - sc(b, p) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            diff = (full[a][key] or 0) - (full[b][key] or 0)
            out[a, b, key] = (diff, lo, hi)
            L.append(f"| {a} − {b} | {key} | {diff * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    d, lo, hi = out["e101_ctx", "e94_raw", "now"]
    du, lou, hiu = out["e101_ctx", "e94_raw", "understanding"]
    L += ["", f"Rule (EXPERIMENTS.md E101, fixed before): (i) the running context explains live's `now` loss if ctx − raw on `now` ≥ +4 "
          f"points with the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f}); "
          f"(ii) it explains the understanding gap if ctx − raw on understanding > 0 with the interval excluding 0: "
          f"{'met' if du > 0 and lou > 0 else 'not met'} ({du * 100:+.1f}, {lou * 100:+.1f} … {hiu * 100:+.1f})."]
    Path("results/understanding/e101_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    observe(sys.argv[2:]) if sys.argv[1] == "observe" else compare()
