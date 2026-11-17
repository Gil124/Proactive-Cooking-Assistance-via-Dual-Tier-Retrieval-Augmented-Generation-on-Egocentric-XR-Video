"""Understanding of a run's models on a subset of videos, from the cached reader answers (no API).
Used by E23 to put dev06b's models on the three screen videos.
Usage: uv run python scripts/subset_understanding.py dev06b --videos 22_137 16_44 22_26 --passes 2
"""
import argparse
import json
import statistics
import sys

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import _mean_summaries, questions, summarise  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("--videos", nargs="+", required=True)
ap.add_argument("--passes", type=int, default=2)
args = ap.parse_args()
qs = [q for q in questions("dev") if q["video"] in args.videos]
print("| Model | Understanding | Passes | Now | When ±10 s | Order | Presence | Error | False yes | s / call |")
print("|---|---|---|---|---|---|---|---|---|---|")
for md in sorted(p for p in (RUNS / args.run).iterdir() if p.is_dir()):
    sums = []
    for p in range(1, args.passes + 1):
        sfx = "" if p == 1 else f".p{p}"
        res = {v: json.loads((md / f"{v}.understanding{sfx}.json").read_text())
               for v in args.videos if (md / f"{v}.understanding{sfx}.json").exists()}
        if len(res) == len(args.videos):
            sums.append(summarise(qs, res))
    if not sums:
        continue
    s = _mean_summaries(sums)
    ms = [r["ms"] for v in args.videos for r in map(json.loads, open(md / f"{v}.jsonl"))
          if r.get("called") and r.get("ms")]
    print(f"| {md.name} | **{s['understanding']:.0%}** | "
          f"{'/'.join(f'{x:.0%}' for x in s['pass_understanding'])} | {s['now']:.0%} | "
          f"{s['when_10s']:.0%} | {s['order']:.0%} | {s['presence']:.0%} | {s['error']:.0%} | "
          f"{s['presence_false_yes']:.0%} | {statistics.median(ms) / 1000 if ms else float('nan'):.2f} |")
