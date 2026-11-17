"""FU6b: the spurious-label rate q (k2/EXPERIMENTS.md FU6b). No model.

FU6's degraded oracle with q swept at w = 0.1, plus FU4's raw 3-of-4 with a parent seen only after
2 labels. Writes results/fusion/fu6b_spurious.md. Usage: uv run python scripts/fusion/fu6b_spurious.py
"""
import sys
from pathlib import Path

sys.argv = sys.argv[:1]
sys.path.insert(0, "scripts/fusion")
import fu6_noise_sweep as f6  # noqa: E402

f4 = f6.f4
DETS = ("raw 3-of-4", "raw 3-of-4, parent seen twice", "DAG online")
L = ["# FU6b — the spurious-label rate", "",
     "Cells: recall ≤ 60 s / false alerts per 10 min / precision; ✓ = FU4's rule met. w = 0.1, 3 seeds.", "",
     "## Real labels (once per step)", "", "| Labels | " + " | ".join(DETS) + " |", "|---|" + "---|" * len(DETS)]
for arm in ("B", "D", "O"):
    sm = f6.summary(f4.run(arm, only=DETS, once=True))
    L.append(f"| {arm} | " + " | ".join(f6.fmt(sm[d]) for d in DETS) + " |")
L += ["", "## Degraded oracle", "", "| silent s | spurious q | " + " | ".join(DETS) + " |", "|---|---|" + "---|" * len(DETS)]
for s in (0.25, 0.5, 0.64):
    for q in (0.0, 0.01, 0.02, 0.04, 0.072):
        runs = []
        for seed in range(3):
            f6.degrade(s, 0.1, q, seed)
            runs.append(f6.summary(f4.run("N", only=DETS, once=True)))
        a = f6.avg(runs)
        L.append(f"| {s} | {q} | " + " | ".join(f6.fmt(a[d]) for d in DETS) + " |")
        print(L[-1], flush=True)
Path("results/fusion/fu6b_spurious.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
