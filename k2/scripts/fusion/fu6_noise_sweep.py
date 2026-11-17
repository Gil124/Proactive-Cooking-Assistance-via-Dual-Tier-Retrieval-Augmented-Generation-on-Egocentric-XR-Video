"""FU6: how good must K2 be for recipe-order alerts? (k2/EXPERIMENTS.md FU6). No model.

FU4's streams and detectors (once per violated step) on oracle labels degraded i.i.d. per call:
a K1-step call is silent with probability s, else a wrong K1 class with probability w; a non-K1
call gets a random K1 class with probability q. Also the real arm B / D labels, and a δ sweep of
the DAG tracker at K2 v3's point. Writes results/fusion/fu6_noise_sweep.md.
Usage: uv run python scripts/fusion/fu6_noise_sweep.py
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, "scripts/fusion")
import fu4_detector as f4  # noqa: E402

f3, STEPS = f4.f3, f4.STEPS
DETS = ("raw", "raw 3-of-4", "DAG online")
Q = 0.072
K2 = {"B": (0.64, 0.36, 0.072), "D": (0.55, 0.28, 0.158)}


def degrade(s, w, q, seed):
    rng = random.Random(seed)
    for r in f3.rows:
        g = r["gold"]
        if g in STEPS:
            x = rng.random()
            r["N"] = "other" if x < s else (rng.choice([c for c in STEPS if c != g]) if rng.random() < w else g)
        else:
            r["N"] = rng.choice(STEPS) if rng.random() < q else "other"


def summary(res):
    res = res[0]  # run() returns (results, edit kinds)
    out = {}
    for d, rr in res.items():
        out[d] = (rr["fa"] / rr["min"] * 10, rr["hit60"] / rr["ev"], rr["in"] / rr["all"] if rr["all"] else float("nan"))
    return out


def ok(fa, rec, prec):
    return fa <= 1 and rec >= 0.5 and prec >= 0.7


def avg(runs):
    return {d: tuple(sum(r[d][k] for r in runs) / len(runs) for k in range(3)) for d in runs[0]}


def fmt(t):
    fa, rec, prec = t
    return f"{rec:.0%} / {fa:.2f} / {prec:.0%}{' ✓' if ok(fa, rec, prec) else ''}"


def main():
    L = ["# FU6 — how good must K2 be for recipe-order alerts?", "",
         "FU4 streams (13 K1-clean dev videos, 67 synthetic deviations), detectors once per violated step. "
         "Cells: recall ≤ 60 s / false alerts per 10 min (unedited) / precision; ✓ = FU4's rule met "
         f"(recall ≥ 50 %, ≤ 1 / 10 min, precision ≥ 70 %). Degraded oracle: q = {Q}, mean of 3 seeds.", "",
         "## Real labels (once per step)", "", "| Labels | " + " | ".join(DETS) + " |", "|---|" + "---|" * len(DETS)]
    for arm in ("B", "D", "O"):
        sm = summary(f4.run(arm, only=DETS, once=True))
        L.append(f"| {arm} | " + " | ".join(fmt(sm[d]) for d in DETS) + " |")
    L += ["", "## Degraded oracle", "", "| silent s | wrong w | " + " | ".join(DETS) + " |", "|---|---|" + "---|" * len(DETS)]
    points = [(s, w) for s in (0.0, 0.25, 0.5, 0.64) for w in (0.0, 0.1, 0.2, 0.36)]
    for s, w in points:
        runs = []
        for seed in range(3):
            degrade(s, w, Q, seed)
            runs.append(summary(f4.run("N", only=DETS, once=True)))
        a = avg(runs)
        L.append(f"| {s} | {w} | " + " | ".join(fmt(a[d]) for d in DETS) + " |")
        print(L[-1], flush=True)
    L += ["", "## K2 points simulated (validity check against the real labels above)", "",
          "| Point | " + " | ".join(DETS) + " |", "|---|" + "---|" * len(DETS)]
    for arm, (s, w, q) in K2.items():
        runs = []
        for seed in range(3):
            degrade(s, w, q, seed)
            runs.append(summary(f4.run("N", only=DETS, once=True)))
        a = avg(runs)
        L.append(f"| {arm}: s {s}, w {w}, q {q} | " + " | ".join(fmt(a[d]) for d in DETS) + " |")
    L += ["", "## δ sweep, DAG online (real arm B labels; simulated K2 point B)", "", "| δ | real B | simulated B |", "|---|---|---|"]
    for delta in (0.02, 0.1, 0.3):
        f3.DELTA = delta
        real = summary(f4.run("B", only=("DAG online",), once=True))["DAG online"]
        runs = []
        for seed in range(3):
            degrade(*K2["B"], seed)
            runs.append(summary(f4.run("N", only=("DAG online",), once=True)))
        L.append(f"| {delta} | {fmt(real)} | {fmt(avg(runs)['DAG online'])} |")
    f3.DELTA = 0.02
    out = Path("results/fusion")
    (out / "fu6_noise_sweep.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
