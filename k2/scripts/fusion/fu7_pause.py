"""FU7: can a non-urgent suggestion wait for a pause? (k2/EXPERIMENTS.md FU7). No model.

Alert moments = every K1 gold step start on dev + 12 s. Pause signals from K2 v3: P1 the action
memory entry unchanged for >= 8 s; P2 the latest call's action has no verb family (holding,
standing, looking); P1 or P2; reference: a gap between gold steps. Share of alerts with a pause
within 15 s, median added delay, share of K2 pause time inside a gold step.
Writes results/fusion/fu7_pause.md. Usage: uv run python scripts/fusion/fu7_pause.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import families  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
WAIT, STEADY, AFTER, DT = 15.0, 8.0, 12.0, 0.5

gold = {v: [] for v in DEV}
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["label"]))


def signals(v):
    calls = [(r["t"], (r["obs"].get("text") or {}).get("action", ""))
             for r in map(json.loads, open(RUNS / RUN / M / f"{v}.jsonl")) if r.get("called") and r.get("obs")]
    act = json.load(open(RUNS / RUN / M / f"{v}.memory.json"))["tracks"]["action"]
    end = max(calls[-1][0], max(b for _, b, _ in gold[v]))
    ts = np.arange(0, end, DT)
    p1, p2, gg, busy = [], [], [], []
    for t in ts:
        cur = [e for e in act if e["t_start"] <= t]
        p1.append(bool(cur) and t - cur[-1]["t_start"] >= STEADY)
        last = [a for tc, a in calls if tc <= t]
        p2.append(bool(last) and not families(last[-1]))
        inside = any(a <= t < b for a, b, _ in gold[v])
        gg.append(not inside)
        busy.append(inside)
    return ts, {"P1 steady memory": np.array(p1), "P2 idle note": np.array(p2),
                "P1 or P2": np.array(p1) | np.array(p2), "gold gap (reference)": np.array(gg)}, np.array(busy)


res = {}
for v in DEV:
    ts, sig, busy = signals(v)
    alerts = [a + AFTER for a, b, c in gold[v] if c != "other" and a + AFTER < ts[-1]]
    for name, x in sig.items():
        rr = res.setdefault(name, {"hit": 0, "n": 0, "delay": [], "on": 0, "busy": 0, "all": 0})
        rr["on"] += int(x.sum())
        rr["all"] += len(x)
        rr["busy"] += int((x & busy).sum())
        for t in alerts:
            w = np.nonzero((ts >= t) & (ts <= t + WAIT) & x)[0]
            rr["n"] += 1
            if len(w):
                rr["hit"] += 1
                rr["delay"].append(ts[w[0]] - t)
L = ["# FU7 — waiting for a pause", "",
     f"Alert moments: every K1 gold step start on dev + {AFTER:.0f} s ({res['P1 steady memory']['n']}); "
     f"wait ≤ {WAIT:.0f} s; K2 v3 `{RUN}`.", "",
     "| Pause signal | share of time on | alerts with a pause ≤ 15 s | median added delay | share of the signal's time inside a gold step |",
     "|---|---|---|---|---|"]
for name, rr in res.items():
    md = f"{np.median(rr['delay']):.1f} s" if rr["delay"] else "–"
    L.append(f"| {name} | {rr['on'] / rr['all']:.0%} | {rr['hit'] / rr['n']:.0%} ({rr['hit']} / {rr['n']}) | {md} | {rr['busy'] / max(rr['on'], 1):.0%} |")
Path("results/fusion/fu7_pause.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
