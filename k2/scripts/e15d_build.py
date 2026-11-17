"""E15d: segments cut at the union of dev06b's text-change starts and CLIP prediction-error
boundaries (both detect; the VLM note at or after each cut is the text). data/runs/dev15d."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.boundaries import boundaries  # noqa: E402
from k2_bench.memory import build_with_cuts  # noqa: E402

SRC, OUT, MID = Path("data/runs/dev06b"), Path("data/runs/dev15d"), "qwen35_4b_mlx4"
ENC = Path("data/runs/devmac02/clip_l14")
meta = json.loads((SRC / "meta.json").read_text())
meta.update(run_id="dev15d", models={MID: meta["models"][MID]},
            note="E15d: cuts = dev06b text-change starts ∪ CLIP prediction-error boundaries")
(OUT / MID).mkdir(parents=True, exist_ok=True)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
shutil.copytree(SRC / "gate", OUT / "gate", dirs_exist_ok=True)
for vid in meta["videos"]:
    for suf in (".jsonl", ".aligned.jsonl"):
        shutil.copy2(SRC / MID / f"{vid}{suf}", OUT / MID / f"{vid}{suf}")
    rows = [r for r in map(json.loads, open(ENC / f"{vid}.jsonl")) if "emb_i" in r]
    e = np.load(ENC / f"{vid}.emb.npy").astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    cuts = boundaries(np.array([r["t"] for r in rows]), e[[r["emb_i"] for r in rows]], w=2.0, z=3.0)
    mem = json.loads((SRC / MID / f"{vid}.memory.json").read_text())
    text_starts = {s["t_start"] for tr in mem["tracks"].values() for s in tr[1:]}
    m2 = build_with_cuts(OUT / MID, vid, sorted(set(cuts.tolist()) | text_starts))
    print(vid, {k: len(v) for k, v in m2["tracks"].items()})
