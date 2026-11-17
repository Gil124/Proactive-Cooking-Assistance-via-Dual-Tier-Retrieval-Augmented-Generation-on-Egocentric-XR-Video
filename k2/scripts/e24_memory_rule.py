"""E24 (EXPERIMENTS.md): is "slow to update" the model or K2's memory rule? Rebuilds the
memory of devall01's notes (no new VLM calls) under each rule arm into data/runs/dev24{arm}/,
then measures, per model, without any API:
  change delay  median s from a gold step start to the first new memory entry (action or food)
                in [-2, +30] s, and % within 5 s (author: "slow is not noticing it is now different")
  entries/min   new memory entries per minute (more = jumpier)
  short         % of action entries shorter than 8 s (flicker proxy)
  quiet new     new entries per minute inside the middle of gold steps longer than 40 s, away
                (> 10 s) from any step boundary: a proxy for changing when nothing happens
                (imperfect: non-recipe actions are real changes, A16)
Writes results/e24_memory_rule.md. Then score chosen arms with
  uv run k2 understand --run dev24{arm} --passes 3
Usage: uv run python scripts/e24_memory_rule.py
"""
import json
import os
import random
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench import memory, segments  # noqa: E402
from k2_bench.paths import RUNS, load_config  # noqa: E402

SRC = "devall01"
MODELS = ["gemini_flash_ceiling", "qwen35_4b_mlx4", "qwen3vl_8b_or", "qwen35_2b_mlx4"]
ARMS = {  # arm: (compare, new_below, min_segment_s)
    "a": ("first", 0.50, 6.0),     # current rule (sanity: must equal devall01)
    "b": ("first", 0.50, 3.0),     # a one-call change (4 s) survives
    "c": ("first", 0.50, 0.0),     # no flicker merge
    "d": ("previous", 0.50, 6.0),  # compare with the previous note
    "e": ("previous", 0.50, 3.0),
    "f": ("first", 0.60, 3.0),     # more sensitive wording threshold
}
meta = json.loads((RUNS / SRC / "meta.json").read_text())
gold = segments.load()
base_cfg = load_config("k2_memory")


def build_arm(arm, compare, below, min_s):
    out = RUNS / f"dev24{arm}"
    cfg = {**base_cfg, "text_compare": compare, "text_new_segment_below": below,
           "min_segment_s": min_s}
    memory.load_config = lambda name: cfg if name == "k2_memory" else load_config(name)
    for m in MODELS:
        (out / m).mkdir(parents=True, exist_ok=True)
        for v in meta["videos"]:
            for ext in ("jsonl", "aligned.jsonl"):
                src, dst = RUNS / SRC / m / f"{v}.{ext}", out / m / f"{v}.{ext}"
                if src.exists() and not dst.exists():
                    os.symlink(src.resolve(), dst)
            if (out / m / f"{v}.jsonl").exists():
                memory.build(out / m, v)
    (out / "meta.json").write_text(json.dumps(
        {**meta, "run_id": f"dev24{arm}", "models": MODELS,
         "e24_rule": {"compare": compare, "new_below": below, "min_segment_s": min_s}}, indent=1))
    memory.load_config = load_config
    return out


def metrics(run_dir, m):
    rng = random.Random(0)
    chance = []
    delays, n_new, minutes, short, n_act, quiet, quiet_min = [], 0, 0.0, 0, 0, 0, 0.0
    for v in meta["videos"]:
        p = run_dir / m / f"{v}.memory.json"
        if not p.exists():
            continue
        tr = json.loads(p.read_text())["tracks"]
        starts = sorted({s["t_start"] for k in ("action", "food") for s in tr.get(k, [])
                         if s["t_start"] > 0})
        g = gold.get(v, [])
        bounds = sorted({s["t_start"] for s in g} | {s["t_end"] for s in g})
        dur = max([s["t_end"] for k in tr.values() for s in k] + [1.0])
        minutes += dur / 60
        n_new += len(starts)
        for s in tr.get("action", []):
            n_act += 1
            short += s["t_end"] - s["t_start"] < 8
        for s in g:
            hit = [t - s["t_start"] for t in starts if -2 <= t - s["t_start"] <= 30]
            if hit:
                delays.append(min(hit, key=abs) if min(hit) < 0 else min(hit))
            for _ in range(5):  # chance: the same test at random times of the video
                r = rng.uniform(0, max(dur - 30, 1))
                chance.append(any(-2 <= t - r <= 5 for t in starts))
            if s["t_end"] - s["t_start"] > 40:
                lo, hi = s["t_start"] + 10, s["t_end"] - 10
                quiet_min += (hi - lo) / 60
                quiet += sum(lo < t < hi and all(abs(t - b) > 10 for b in bounds) for t in starts)
    n_gold = sum(len(gold.get(v, [])) for v in meta["videos"])
    return {"delay": st.median(delays) if delays else None,
            "within5": sum(d <= 5 for d in delays) / n_gold,
            "found": len(delays) / n_gold, "chance5": sum(chance) / max(len(chance), 1), "per_min": n_new / minutes,
            "short": short / max(n_act, 1), "quiet": quiet / max(quiet_min, 1e-9)}


rows = []
for arm, (compare, below, min_s) in ARMS.items():
    d = build_arm(arm, compare, below, min_s)
    for m in MODELS:
        rows.append((arm, compare, below, min_s, m, metrics(d, m)))
        print(arm, m, rows[-1][-1], flush=True)
src_m = {m: metrics(RUNS / SRC, m) for m in MODELS}

lines = ["# E24 — memory rule arms on devall01's notes (no new VLM calls)", "",
         "Change delay: gold step start → first new memory entry in [−2, +30] s (median; % of all "
         "gold steps within 5 s; chance = the same test at random times; lift = the difference). Quiet new: new entries per minute in the middle "
         "of gold steps > 40 s, > 10 s from any boundary (proxy for changing when nothing happens).",
         "", "| Arm | Compare | Below | Merge < s | Model | Delay | ≤ 5 s | Chance ≤ 5 s | Lift | Entries / min "
         "| Short action | Quiet new / min |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for arm, compare, below, min_s, m, r in rows:
    lines.append(f"| {arm} | {compare} | {below:.2f} | {min_s:g} | {m} | {r['delay']:.1f} s | "
                 f"{r['within5']:.0%} | {r['chance5']:.0%} | {r['within5'] - r['chance5']:+.0%} | {r['per_min']:.2f} | {r['short']:.0%} | "
                 f"{r['quiet']:.2f} |")
lines += ["", "Sanity (devall01 as stored): " + "; ".join(
    f"{m} {r['delay']:.1f} s, {r['per_min']:.2f}/min" for m, r in src_m.items())]
Path("results/e24_memory_rule.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
