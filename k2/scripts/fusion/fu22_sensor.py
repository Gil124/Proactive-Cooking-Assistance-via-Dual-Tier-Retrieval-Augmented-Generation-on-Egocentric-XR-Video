"""FU22 (CPU part): does K2's newest look move K2 toward what recipe alerts need? (k2/EXPERIMENTS.md FU22)

The newest look's CaptainCook4D log (data/runs/fu22/e207_live_defs/V.jsonl, from scripts/fusion/fu22_cc4d_look.py) is
written in FU2's input format (RUNS/fu22/qwen35_4b_mlx4/V.jsonl) and labelled by FU2's own matcher (arm B, unchanged:
scripts/fusion/fu2_matching.py fu22). K2 v3 = FU2's stored labels of dev38_clean (s 0.637, w 0.358, q 0.072 on all 14
dev videos, as published in FU6). s = share of K1-step calls with no K1 label; w = wrong K1 class among labelled K1-step
calls; q = share of calls outside K1 steps given a K1 label. Per-video bootstrap of the differences.
Writes results/fusion/fu22_sensor.md. Usage: uv run python scripts/fusion/fu22_sensor.py [--src DIR]
(--src: another E207-format log folder, e.g. data/runs/fu22_smoke/e207_live_defs for the smoke test)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts"]
from e185_hd_epic import boot  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

FU2 = Path("results/fusion")


def convert(src, run, grid=None):
    """E207 rows → FU2's input format; grid: keep the first look at or after each multiple of `grid` s (FU4's 4 s base)."""
    out = RUNS / run / "qwen35_4b_mlx4"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*.jsonl")):
        rows = [json.loads(x) for x in open(f)]
        if grid:
            keep, nxt = [], 0.0
            for r in rows:
                if r["t"] >= nxt:
                    keep.append(r)
                    nxt = (r["t"] // grid + 1) * grid
            rows = keep
        (out / f.name).write_text("".join(json.dumps({"t": r["t"], "called": True, "obs": {"text": r["text"]}}) + "\n" for r in rows))
    return sorted(f.stem for f in src.glob("*.jsonl"))


def rates(P):
    k = [p for p in P if p["kind"] == "k1"]
    o = [p for p in P if p["kind"] in ("other", "between")]
    lab = [p for p in k if p["B"] != "other"]
    return {"s": np.mean([p["B"] == "other" for p in k]) if k else np.nan,
            "w": np.mean([p["B"] != p["gold"] for p in lab]) if lab else np.nan,
            "q": np.mean([p["B"] != "other" for p in o]) if o else np.nan, "calls": len(P)}


FU4 = """
import sys; sys.path[:0] = ["scripts/fusion", "scripts", "src"]; sys.argv = ["x", "B", RUN]
import fu3_tracking  # noqa: F401 (FU4 resets argv; importing FU3 first fixes the run)
import fu4_detector as f4
res, _ = f4.run("B", only=("raw", "raw 3-of-4", "raw 3-of-4, parent seen twice"))
for d, r in res.items():
    print(d, "|", r["hit60"] / r["ev"], "|", r["fa"] / r["min"] * 10, "|", r["in"] / max(r["all"], 1))
"""


def fu4(run):
    o = subprocess.run([sys.executable, "-c", FU4.replace("RUN", repr(run))], check=True, capture_output=True, text=True).stdout
    return [[x.strip() for x in line.split("|")] for line in o.strip().splitlines() if "|" in line]


def main(src):
    run = "fu22" if src is None else "fu22_smoke"
    vids = convert(Path(src or "data/runs/fu22/e207_live_defs"), run)
    if run == "fu22_smoke":
        # FU2's DEV is fixed; for the smoke test only the converted videos exist, so stub the others empty.
        for v in "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split():
            p = RUNS / run / "qwen35_4b_mlx4" / f"{v}.jsonl"
            if not p.exists():
                p.write_text("")
    subprocess.run([sys.executable, "scripts/fusion/fu2_matching.py", run], check=True, capture_output=True)
    convert(Path(src or "data/runs/fu22/e207_live_defs"), run + "_4s", grid=4.0)
    if run == "fu22_smoke":
        for v in "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split():
            p = RUNS / (run + "_4s") / "qwen35_4b_mlx4" / f"{v}.jsonl"
            if not p.exists():
                p.write_text("")
    subprocess.run([sys.executable, "scripts/fusion/fu2_matching.py", run + "_4s"], check=True, capture_output=True)
    new = [json.loads(x) for x in open(FU2 / f"fu2_pred_{run}.jsonl")]
    old = [json.loads(x) for x in open(FU2 / "fu2_pred_dev38_clean.jsonl")]
    L = [f"# FU22: K2's newest look on CaptainCook4D dev as a recipe-step sensor ({run}; FU2 arm B labels; objective)", "",
         "FU6b's requirement for word-based recipe alerts: s ≤ 0.25, q ≤ 0.04.", "",
         "| Log | videos | calls | silent s | wrong w | spurious q |", "|---|---|---|---|---|---|"]
    for name, P, vs in (("K2 v3 (dev38_clean)", old, sorted({p["v"] for p in old})), ("newest look (E207 live)", new, vids)):
        for sub, keep in (("all", vs), ("K1-clean (no 22_41)", [v for v in vs if v != "22_41"])):
            r = rates([p for p in P if p["v"] in keep])
            L.append(f"| {name}, {sub} | {len(keep)} | {r['calls']} | {r['s']:.3f} | {r['w']:.3f} | {r['q']:.3f} |")
    both = [v for v in vids if any(p["v"] == v for p in old)]
    d = {k: [rates([p for p in new if p["v"] == v])[k] - rates([p for p in old if p["v"] == v])[k] for v in both] for k in "swq"}
    L += ["", "Per-video differences, newest − K2 v3 (bootstrap 95 %):"]
    iv = {}
    for k in "swq":
        x = [y for y in d[k] if not np.isnan(y)]
        iv[k] = boot(x)
        L.append(f"- {k}: {np.mean(x):+.3f} ({iv[k][0]:+.3f} … {iv[k][1]:+.3f}), {len(x)} videos")
    L += ["", "FU4's detectors (13 K1-clean videos, synthetic deletions and swaps; FU4 assumes one call per 4 s, so the newest "
          "look's log is cut to the first look in each 4 s; recall within 60 s / false alerts per 10 min / precision; "
          "FU4's rule: ≥ 50 % / ≤ 1 / ≥ 70 %):", "", "| Log | Detector | recall | false / 10 min | precision |", "|---|---|---|---|---|"]
    for name, r in (("K2 v3 (dev38_clean)", "dev38_clean"), ("newest look, 4 s grid", run + "_4s")):
        for d, rec, fa, pr in fu4(r):
            L.append(f"| {name} | {d} | {float(rec):.0%} | {float(fa):.2f} | {float(pr):.0%} |")
    met = iv["s"][1] < 0 and iv["q"][1] <= 0.01
    L += ["", f"Rule (EXPERIMENTS.md FU22, fixed before): s falls (interval below 0) and q does not rise (upper end ≤ +0.01): "
          f"{'met' if met else 'not met'}."]
    if run == "fu22":
        Path("results/fusion/fu22_sensor.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else None)
