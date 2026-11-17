"""Schedule experiments without new VLM runs: take the dense notes (`dense01`, Qwen3.5 4B called
every second, ungated) and give each call of a *template* run the dense note nearest in time
(≤ 0.5 s away). The template supplies the schedule (which frames were called): `dev06b` gate +
cap, `devall01` 4 s clock, `dev13` event-first, `dev06c` every gate event, or any future one.
Writes data/runs/{out}/{model}/ with the template's rows and the dense notes, then builds memory.
Sanity check: template dev06b → compare with the real dev06b (approximation error of the
nearest-second substitution).
Usage: uv run python scripts/dense_select.py --template dev06b --out dsel06b
       uv run k2 understand --run dsel06b --passes 3
"""
import argparse
import bisect
import json
import os
import sys

sys.path.insert(0, "src")
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--template", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--dense", default="dense01")
ap.add_argument("--model", default="qwen35_4b_mlx4")
args = ap.parse_args()

tmeta = json.loads((RUNS / args.template / "meta.json").read_text())
out = RUNS / args.out / args.model
out.mkdir(parents=True, exist_ok=True)
gaps = []
for vid in tmeta["videos"]:
    dense_p = RUNS / args.dense / args.model / f"{vid}.jsonl"
    tmpl_p = RUNS / args.template / args.model / f"{vid}.jsonl"
    if not dense_p.exists() or not tmpl_p.exists():
        continue
    dense = [r for r in map(json.loads, open(dense_p)) if r.get("called") and r.get("obs")]
    dt = [r["t"] for r in dense]
    with open(out / f"{vid}.jsonl", "w") as f:
        for r in map(json.loads, open(tmpl_p)):
            if r.get("called"):
                k = bisect.bisect_left(dt, r["t"])
                k = min((j for j in (k - 1, k) if 0 <= j < len(dt)), key=lambda j: abs(dt[j] - r["t"]))
                gaps.append(abs(dt[k] - r["t"]))
                r = {**r, "obs": dense[k]["obs"], "ms": dense[k].get("ms")}
            f.write(json.dumps(r) + "\n")
    aligned = RUNS / args.template / args.model / f"{vid}.aligned.jsonl"
    if aligned.exists() and not (out / f"{vid}.aligned.jsonl").exists():
        os.symlink(aligned.resolve(), out / f"{vid}.aligned.jsonl")  # not used by `understand`
    memory.build(out, vid)
(RUNS / args.out / "meta.json").write_text(json.dumps(
    {**tmeta, "run_id": args.out, "models": {args.model: tmeta["models"].get(args.model, {})},
     "dense_select": {"template": args.template, "dense": args.dense}}, indent=1))
gaps.sort()
print(f"{args.out}: {len(gaps)} calls; median gap to the dense note "
      f"{gaps[len(gaps) // 2]:.2f} s, max {gaps[-1]:.2f} s" if gaps else "no calls")
