"""After a run: K2 memory (what happened, when), then Fusion alignment (K1 terms)."""

from __future__ import annotations

import gc
import json

from rich.console import Console

from k2_bench import memory
from k2_bench.paths import RUNS

console = Console()


def _stale(out, src) -> bool:
    return not out.exists() or out.stat().st_mtime < src.stat().st_mtime


def post_run(run_id: str, force: bool = False) -> None:
    from k2_bench.bench import pick_device
    from k2_bench.fusion_align import Aligner

    run_dir = RUNS / run_id
    meta = json.loads((run_dir / "meta.json").read_text())
    device = pick_device()
    for mid in meta["models"]:
        model_dir = run_dir / mid
        todo = [v for v in meta["videos"] if (model_dir / f"{v}.jsonl").exists()]
        mem_todo = [v for v in todo if force or _stale(model_dir / f"{v}.memory.json",
                                                       model_dir / f"{v}.jsonl")]
        for vid in mem_todo:
            memory.build(model_dir, vid)
        align_todo = [v for v in todo if force or _stale(model_dir / f"{v}.aligned.jsonl",
                                                         model_dir / f"{v}.jsonl")]
        if align_todo:
            aligner = Aligner(mid, device)
            for vid in align_todo:
                aligner.align_video(model_dir, vid)
            del aligner
            gc.collect()
        console.print(f"{mid}: memory {len(mem_todo)}, aligned {len(align_todo)}")
