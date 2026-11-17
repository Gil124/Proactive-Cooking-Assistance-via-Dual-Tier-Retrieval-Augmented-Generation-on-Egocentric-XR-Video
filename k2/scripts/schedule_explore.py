"""E27 + dense notes: which calling schedule, under which memory rule? No VLM calls, no API.

The 4B described every second once (`dense01`, ungated). A schedule is a choice of which of those
notes K2 would have received; the memory is then built under a merge rule and scored like E24
(change delay, lift over chance, entries / min, quiet new; metrics copied from
scripts/e24_memory_rule.py so both read the same).
Schedules: templates of real runs (each call → the dense note nearest in time) and plain clocks.
Sanity: `gate_cap` (template dev06b) vs the real dev06b, same rule, and how often the substituted
note is word for word the real one.
Writes data/runs/dsx_{schedule}_{rule}/ and results/schedule_explore.md.
Usage: uv run python scripts/schedule_explore.py
"""
import bisect
import json
import random
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench import memory, segments  # noqa: E402
from k2_bench.paths import RUNS, load_config  # noqa: E402

M = "qwen35_4b_mlx4"
DENSE = "dense01"
TEMPLATES = {"gate_cap": "dev06b", "gate_all": "dev06c", "clock_4s": "devall01"}
CLOCKS = {"clock_2s": 2, "every_1s": 1}
RULES = {"6s": 6.0, "3s": 3.0}
meta = json.loads((RUNS / DENSE / "meta.json").read_text())
gold = segments.load()
base_cfg = load_config("k2_memory")
dense = {v: [r for r in map(json.loads, open(RUNS / DENSE / M / f"{v}.jsonl"))
             if r.get("called") and r.get("obs")] for v in meta["videos"]}


def schedule_rows(name, v):
    d = dense[v]
    if name in CLOCKS:
        k = CLOCKS[name]
        return [r for r in d if round(r["t"]) % k == 0]
    dt = [r["t"] for r in d]
    out = []
    for r in map(json.loads, open(RUNS / TEMPLATES[name] / M / f"{v}.jsonl")):
        if not r.get("called"):
            continue
        k = bisect.bisect_left(dt, r["t"])
        k = min((j for j in (k - 1, k) if 0 <= j < len(dt)), key=lambda j: abs(dt[j] - r["t"]))
        out.append({**r, "obs": d[k]["obs"], "dense_t": d[k]["t"]})
    return out


def build(name, rule):
    out = RUNS / f"dsx_{name}_{rule}"
    cfg = {**base_cfg, "min_segment_s": RULES[rule]}
    memory.load_config = lambda n: cfg if n == "k2_memory" else load_config(n)
    (out / M).mkdir(parents=True, exist_ok=True)
    calls = 0
    for v in meta["videos"]:
        rows = schedule_rows(name, v)
        calls += len(rows)
        with open(out / M / f"{v}.jsonl", "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        memory.build(out / M, v)
    memory.load_config = load_config
    (out / "meta.json").write_text(json.dumps(
        {**meta, "run_id": out.name, "models": {M: {}},
         "dense_select": {"schedule": name, "dense": DENSE, "min_segment_s": RULES[rule]}},
        indent=1))
    return out, calls


def metrics(run_dir):  # as scripts/e24_memory_rule.py
    rng = random.Random(0)
    chance, delays, n_new, minutes, quiet, quiet_min = [], [], 0, 0.0, 0, 0.0
    for v in meta["videos"]:
        p = run_dir / M / f"{v}.memory.json"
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
        for s in g:
            hit = [t - s["t_start"] for t in starts if -2 <= t - s["t_start"] <= 30]
            if hit:
                delays.append(min(hit, key=abs) if min(hit) < 0 else min(hit))
            for _ in range(5):
                r = rng.uniform(0, max(dur - 30, 1))
                chance.append(any(-2 <= t - r <= 5 for t in starts))
            if s["t_end"] - s["t_start"] > 40:
                lo, hi = s["t_start"] + 10, s["t_end"] - 10
                quiet_min += (hi - lo) / 60
                quiet += sum(lo < t < hi and all(abs(t - b) > 10 for b in bounds) for t in starts)
    n_gold = sum(len(gold.get(v, [])) for v in meta["videos"])
    w5, c5 = sum(d <= 5 for d in delays) / n_gold, sum(chance) / max(len(chance), 1)
    return {"delay": st.median(delays), "within5": w5, "chance5": c5, "lift": w5 - c5,
            "per_min": n_new / minutes, "quiet": quiet / max(quiet_min, 1e-9)}


rows = []
for name in [*TEMPLATES, *CLOCKS]:
    for rule in RULES:
        d, calls = build(name, rule)
        rows.append((name, rule, calls, metrics(d)))
        print(name, rule, calls, rows[-1][-1], flush=True)

# sanity: the dense substitute vs the real gated run (same rule: the real run's stored memory)
real = metrics(RUNS / "dev06b")
same = tot = 0
gaps = []
for v in meta["videos"]:
    for r in schedule_rows("gate_cap", v):
        tot += 1
        gaps.append(abs(r["dense_t"] - r["t"]))
real_txt = {}
for v in meta["videos"]:
    real_txt[v] = {round(r["t"], 1): (r["obs"].get("text") or {}).get("action", "")
                   for r in map(json.loads, open(RUNS / "dev06b" / M / f"{v}.jsonl"))
                   if r.get("called") and r.get("obs")}
    for r in schedule_rows("gate_cap", v):
        same += (r["obs"].get("text") or {}).get("action", "") == real_txt[v].get(round(r["t"], 1))

lines = ["# Calling schedules from dense notes (E27, no VLM calls, no API)", "",
         f"Notes: `{DENSE}` (Qwen3.5 4B every second, ungated). Templates take each call of a real "
         "run and give it the dense note nearest in time. Metrics as E24: change delay (median s from "
         "a gold step start to a new memory entry), ≤ 5 s and chance, lift = difference, entries / "
         "min, quiet new = new entries per min inside long steps away from boundaries (jumpiness).",
         "", "| Schedule | Merge < s | Calls | Delay | ≤ 5 s | Chance | Lift | Entries / min | Quiet new / min |",
         "|---|---|---|---|---|---|---|---|---|"]
for name, rule, calls, r in rows:
    lines.append(f"| {name} | {rule} | {calls} | {r['delay']:.1f} s | {r['within5']:.0%} | "
                 f"{r['chance5']:.0%} | {r['lift']:+.0%} | {r['per_min']:.2f} | {r['quiet']:.2f} |")
lines += ["", f"Sanity, `gate_cap` vs the real `dev06b` (6 s rule as stored): real delay "
          f"{real['delay']:.1f} s, lift {real['lift']:+.0%}, {real['per_min']:.2f} entries / min; "
          f"median time gap to the substituted note {st.median(gaps):.2f} s; the substituted "
          f"Action line is word for word the real one in {same / max(tot, 1):.0%} of {tot} calls."]
Path("results/schedule_explore.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
