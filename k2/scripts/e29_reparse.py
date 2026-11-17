"""E29: re-parse cached LOCAL reader / judge replies with the tolerant parser (DeepSeek files untouched).
Usage: uv run python scripts/e29_reparse.py [--slug .Lqwen359bmlx4bit]"""
import argparse
import json
import sys

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import parse_json_list  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--slug", default=".Lqwen359bmlx4bit")
args = ap.parse_args()
fixed = 0
for f in RUNS.glob(f"*/*/*.understanding*{args.slug}.json"):
    if f.is_symlink():
        continue
    d = json.loads(f.read_text())
    a = {x.get("qid"): x for x in parse_json_list(d["raw_reader"])}
    j = {x.get("qid"): x for x in parse_json_list(d.get("raw_judge", ""))} if d.get("raw_judge") else d["judged"]
    if len(a) > len(d["answers"]) or len(j) > len(d["judged"]):
        d["answers"], d["judged"] = a, j
        f.write_text(json.dumps(d, indent=1))
        fixed += 1
        print(f, len(a))
print("re-parsed", fixed)
