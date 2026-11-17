"""E15b: dev06b's Qwen3.5 4B notes, memory cut at CLIP prediction-error boundaries (light model
decides when, VLM says what). Copies the observations into data/runs/dev15b (never touches
dev06b), writes the memory, then score with `k2 understand --run dev15b`.
Boundaries: CLIP ViT-L/14 embeddings from devmac02 (same 4 fps timestamps), w = 2 s, z = 3
(fixed from E15 before any understanding score)."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.boundaries import boundaries  # noqa: E402
from k2_bench.memory import build_with_cuts  # noqa: E402

SRC, OUT, MID = Path("data/runs/dev06b"), Path("data/runs/dev15b"), "qwen35_4b_mlx4"
ENC = Path("data/runs/devmac02/clip_l14")
meta = json.loads((SRC / "meta.json").read_text())
meta.update(run_id="dev15b", models={MID: meta["models"][MID]},
            note="E15b: dev06b notes, memory cut at CLIP prediction-error boundaries (w=2, z=3)")
(OUT / MID).mkdir(parents=True, exist_ok=True)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
for vid in meta["videos"]:
    for suf in (".jsonl", ".aligned.jsonl"):
        shutil.copy2(SRC / MID / f"{vid}{suf}", OUT / MID / f"{vid}{suf}")
    rows = [json.loads(line) for line in open(ENC / f"{vid}.jsonl")]
    rows = [r for r in rows if "emb_i" in r]
    e = np.load(ENC / f"{vid}.emb.npy").astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    cuts = boundaries(np.array([r["t"] for r in rows]), e[[r["emb_i"] for r in rows]], w=2.0, z=3.0)
    mem = build_with_cuts(OUT / MID, vid, cuts.tolist())
    print(vid, len(cuts), "cuts;", {k: len(v) for k, v in mem["tracks"].items()})
