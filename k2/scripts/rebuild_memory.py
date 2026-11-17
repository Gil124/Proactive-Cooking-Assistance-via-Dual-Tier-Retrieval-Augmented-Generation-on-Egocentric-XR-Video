"""Rebuild a run's memory under other memory settings, into a new run folder (no VLM calls).

The new run links the source run's per-call notes ({vid}.jsonl) and builds {vid}.memory.json
with config/k2_memory.yaml overridden by KEY=VALUE pairs; meta.json records the overrides.
Usage: uv run python scripts/rebuild_memory.py dev21c dev21c_cl segment_text=claims [--model M]
"""
import argparse
import json
import sys

import yaml

sys.path.insert(0, "src")
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS, load_config  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("overrides", nargs="*")
ap.add_argument("--model", action="append")
args = ap.parse_args()
over = {k: yaml.safe_load(v) for k, v in (o.split("=", 1) for o in args.overrides)}
cfg = {**load_config("k2_memory"), **over}
memory.load_config = lambda n: cfg if n == "k2_memory" else load_config(n)
meta = json.loads((RUNS / args.src / "meta.json").read_text())
models = args.model or list(meta["models"])
for mid in models:
    src, dst = (RUNS / args.src / mid).resolve(), RUNS / args.dst / mid
    dst.mkdir(parents=True, exist_ok=True)
    for vid in meta["videos"]:
        f = src / f"{vid}.jsonl"
        if not f.exists():
            continue
        link = dst / f.name
        if not link.exists():
            link.symlink_to(f)
        memory.build(dst, vid)
mm = meta["models"]
meta.update(run_id=args.dst, models={m: (mm[m] if isinstance(mm, dict) else {}) for m in models},
            memory_rebuild={"from": args.src, "overrides": over})
(RUNS / args.dst / "meta.json").write_text(json.dumps(meta, indent=1))
print(f"{args.dst}: {len(models)} models, overrides {over}")
