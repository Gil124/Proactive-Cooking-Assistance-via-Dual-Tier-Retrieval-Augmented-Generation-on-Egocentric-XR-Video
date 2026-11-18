"""E39: download the GoPro 360p video of the CaptainCook4D recordings outside the two egg recipes.

Training data for a verb head that has never seen the egg recipes (k2/EXPERIMENTS.md E39). Same
dataset and Box links as `k2 fetch` (src/k2_bench/datasets/captaincook4d.py); segments.csv is not
touched (the egg recipes stay the benchmark). Resumable; media stay out of git (data/ is ignored).
Usage: uv run python scripts/fetch_other_recipes.py
"""
import json
import sys

sys.path.insert(0, "src")
from rich.progress import Progress  # noqa: E402

from k2_bench.datasets.captaincook4d import OUT, _cfg, _download, _get_json  # noqa: E402

steps = json.loads((OUT / "annotations" / "complete_step_annotations.json").read_text())
eggs = set(_cfg()["activities"])
rids = sorted(r for r, rec in steps.items() if rec["activity_name"] not in eggs)
links = _get_json(_cfg()["links_url"])
print(f"{len(rids)} recordings outside {sorted(eggs)}", flush=True)
with Progress() as progress:
    for rid in rids:
        url = links.get(rid, {}).get("gopro_360p")
        if url is None:
            print(f"{rid}: no GoPro 360p, skipped", flush=True)
            continue
        try:
            _download(url, OUT / "video" / f"{rid}_360p.mp4", progress)
        except Exception as e:  # keep going; a rerun resumes
            print(f"{rid}: failed ({e})", flush=True)
print("done", flush=True)
