"""E34c: split observer, offline. Food / Action from the no-anchor prompt (dev34) and the items
track from the anchored prompt (dev38_clean), as if K2 asked two short prompts per gate frame.
Both runs share the gate, so their call times are identical (checked here). No VLM calls.
Writes data/runs/dev34c/. Usage: uv run python scripts/e34c_split_observer.py
"""
import json
import shutil
import sys

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
A, B, OUT = RUNS / "dev34", RUNS / "dev38_clean", RUNS / "dev34c"
meta = json.loads((A / "meta.json").read_text())
(OUT / M).mkdir(parents=True, exist_ok=True)
for v in meta["videos"]:
    ta = [round(r["t"], 2) for r in map(json.loads, open(A / M / f"{v}.jsonl")) if r.get("called")]
    tb = [round(r["t"], 2) for r in map(json.loads, open(B / M / f"{v}.jsonl")) if r.get("called")]
    assert ta == tb, f"call times differ on {v}"
    shutil.copy(A / M / f"{v}.jsonl", OUT / M / f"{v}.jsonl")
    mem = json.loads((A / M / f"{v}.memory.json").read_text())
    mem["tracks"]["items"] = json.loads((B / M / f"{v}.memory.json").read_text())["tracks"]["items"]
    (OUT / M / f"{v}.memory.json").write_text(json.dumps(mem, indent=1))
(OUT / "meta.json").write_text(json.dumps(
    {**meta, "run_id": "dev34c", "split_observer": {"food_action": "dev34", "items": "dev38_clean"}},
    indent=1))
print("wrote", OUT)
