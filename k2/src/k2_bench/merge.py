"""
Combine runs made with the same settings (videos, fps, gate) into one, so models that ran in
different places (Mac, MLX, OpenRouter, the 5090) are rendered and scored side by side.
Model folders are symlinked, not copied.
"""

from __future__ import annotations

import json
import shutil

from k2_bench.paths import RUNS

SAME = ("dataset", "split", "splits_sha256", "fps", "max_seconds", "gated", "gate", "videos")


def merge_runs(run_ids: list[str], into: str) -> str:
    metas = [json.loads((RUNS / r / "meta.json").read_text()) for r in run_ids]
    for key in SAME:
        values = {json.dumps(m.get(key), sort_keys=True) for m in metas}
        if len(values) > 1:
            raise SystemExit(f"Runs differ in {key}; cannot merge")
    out = RUNS / into
    out.mkdir(parents=True, exist_ok=True)
    merged = {**metas[0], "run_id": into, "merged_from": run_ids, "models": {}, "skipped": {},
              "env_by_run": {r: m["env"] for r, m in zip(run_ids, metas)}}
    # Reportable only if every source run is.
    merged["env"] = {**metas[0]["env"],
                     "reportable": all(m["env"]["reportable"] for m in metas)}
    for run_id, meta in zip(run_ids, metas):
        for mid, info in meta["models"].items():
            if mid in merged["models"]:
                raise SystemExit(f"{mid} is in more than one run")
            link = out / mid
            if link.is_symlink() or link.exists():
                link.unlink() if link.is_symlink() else shutil.rmtree(link)
            link.symlink_to((RUNS / run_id / mid).resolve(), target_is_directory=True)
            merged["models"][mid] = {**info, "run": run_id}
        merged["skipped"].update(meta["skipped"])
    for mid in merged["models"]:
        merged["skipped"].pop(mid, None)
    shutil.copytree(RUNS / run_ids[0] / "gate", out / "gate", dirs_exist_ok=True)
    (out / "meta.json").write_text(json.dumps(merged, indent=1))
    return into
