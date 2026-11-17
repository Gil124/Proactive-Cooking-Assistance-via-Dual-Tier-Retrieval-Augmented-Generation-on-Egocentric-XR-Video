"""Review pages for a few models of a run, from cached answers (no API calls): fewer lanes to
compare by eye. Writes results/runs/{run}/{sub}/; plays the plain video (the grid shows all).
Usage: uv run python scripts/focus_pages.py devall01 focus qwen35_4b_mlx4 qwen3vl_8b_or gemini_flash_ceiling
"""
import json
import sys

sys.path.insert(0, "src")
from k2_bench.paths import RESULTS, RUNS  # noqa: E402
from k2_bench.understanding import answer_video, questions  # noqa: E402
from k2_bench.understanding_html import write_pages  # noqa: E402

run_id, sub, models = sys.argv[1], sys.argv[2], sys.argv[3:]
meta = json.loads((RUNS / run_id / "meta.json").read_text())
qs = questions(meta.get("split", "dev"))
full = json.loads((RESULTS / "runs" / run_id / "understanding.json").read_text())
per_model = {}
for m in models:
    for v in sorted({q["video"] for q in qs}):
        r = answer_video(run_id, m, v, [q for q in qs if q["video"] == v])
        if r is not None:
            per_model.setdefault(m, {})[v] = r
summary = {**full, "models": {m: full["models"][m] for m in per_model}}
write_pages(run_id, meta, qs, per_model, summary, sub=sub, grid=False)
print(f"Wrote results/runs/{run_id}/{sub}/index.html ({len(per_model)} models)")
