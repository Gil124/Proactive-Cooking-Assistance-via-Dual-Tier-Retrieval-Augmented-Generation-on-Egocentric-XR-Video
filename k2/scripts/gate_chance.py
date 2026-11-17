"""Gate chance level (E13–E17 prerequisite): how much of the E03b gate's event recall its
forwarding rate gives by itself. Event-frame times are shifted circularly at random within
each video (200 shifts, seed 0), as for boundary F1 chance (E04). Reads data/runs/dev06b/gate."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

TOLS = (0.5, 1.0, 1.5, 2.0, 3.0, 5.0)
EVENT = {"first", "depth", "settle"}
gate = Path("data/runs/dev06b/gate")
starts = defaultdict(list)
for r in csv.DictReader(open("data/datasets/captaincook4d/segments.csv")):
    starts[r["video_id"]].append(float(r["t_start"]))
rng = np.random.default_rng(0)
real, chance, n = np.zeros(len(TOLS)), np.zeros(len(TOLS)), 0
for f in sorted(gate.glob("*.json")):
    g = json.loads(f.read_text())
    t = np.array(g["signals"]["t"])
    ev = t[[r in EVENT for r in g["reasons"]]]
    st = np.array([s for s in starts[f.stem] if s <= t[-1]])
    n += len(st)
    hit = lambda e: np.array([[np.any(np.abs(e - s) <= tol) for s in st] for tol in TOLS]).sum(1)
    real += hit(ev)
    dur = t[-1]
    chance += np.mean([hit((ev + rng.uniform(0, dur)) % dur) for _ in range(200)], axis=0)
print(f"{n} step starts, dev")
print("| Window | Gate event recall | Chance (same frames, shifted) | Margin |")
print("|---|---|---|---|")
for tol, a, b in zip(TOLS, real / n, chance / n):
    print(f"| ±{tol:g} s | {a:.0%} | {b:.0%} | {a - b:+.0%} |")
