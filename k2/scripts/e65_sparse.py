"""E65: K2 v3's memory with a sparse observer, offline (k2/EXPERIMENTS.md E65). No VLM calls.

From dev38_clean's notes, keep a call only if it is ≥ N s after the last kept one; the others become not called. The memory is
rebuilt with K2 v3's code (memory.build). Writes data/runs/e65_s{N}/ for `k2 understand --run e65_s{N}`.
Usage: uv run python scripts/e65_sparse.py 25
"""
import json
import sys

sys.path.insert(0, "src")
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

N = float(sys.argv[1])
M = "qwen35_4b_mlx4"
SRC, OUT = RUNS / "dev38_clean", RUNS / f"e65_s{int(N)}"
meta = json.loads((SRC / "meta.json").read_text())
(OUT / M).mkdir(parents=True, exist_ok=True)
kept = total = 0
for v in meta["videos"]:
    last, rows = None, []
    for r in map(json.loads, open(SRC / M / f"{v}.jsonl")):
        if r.get("called"):
            total += 1
            if last is None or r["t"] - last >= N:
                last = r["t"]
                kept += 1
            else:
                r = {"t": r["t"], "forwarded": r.get("forwarded", True), "called": False}
        rows.append(r)
    with open(OUT / M / f"{v}.jsonl", "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in rows)
    memory.build(OUT / M, v)
(OUT / "meta.json").write_text(json.dumps({**meta, "run_id": OUT.name, "e65_thinned_from": "dev38_clean", "min_gap_s": N},
                                          indent=1))
print(f"wrote {OUT}: kept {kept} of {total} calls ({kept / total:.0%})")
