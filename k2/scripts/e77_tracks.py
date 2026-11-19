"""E77: which K2 tracks the memory needs beside the step log (k2/EXPERIMENTS.md E77). Offline, no VLM calls.

Copies e76_plain_step (fresh plain notes + E70's step log) keeping only the named memory tracks.
Writes data/runs/{OUT}/ for `k2 understand --run {OUT}`.
Usage: uv run python scripts/e77_tracks.py e77_step step | e77_step_action step,action | e77_step_food_items step,food,items
"""
import json
import shutil
import sys

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
SRC_RUN = "e76_plain_step"
OUT_RUN, KEEP = sys.argv[1], sys.argv[2].split(",")


def main():
    src, out = RUNS / SRC_RUN, RUNS / OUT_RUN
    (out / M).mkdir(parents=True, exist_ok=True)
    meta = json.loads((src / "meta.json").read_text())
    for v in meta["videos"]:
        shutil.copy(src / M / f"{v}.jsonl", out / M / f"{v}.jsonl")
        mem = json.loads((src / M / f"{v}.memory.json").read_text())
        assert set(KEEP) <= set(mem["tracks"]), (v, list(mem["tracks"]))
        mem["tracks"] = {k: mem["tracks"][k] for k in KEEP}
        (out / M / f"{v}.memory.json").write_text(json.dumps(mem, indent=1))  # written after the jsonl: not rebuilt
    (out / "meta.json").write_text(json.dumps({**meta, "run_id": OUT_RUN, "e77_from": SRC_RUN, "e77_tracks": KEEP}, indent=1))
    print(f"wrote {out}: tracks {KEEP}")


if __name__ == "__main__":
    main()
