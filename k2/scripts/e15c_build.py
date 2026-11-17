"""E15c: dev06b's own memory (text changes decide), each segment start snapped back to the
latest CLIP prediction-error boundary within 4 s (light model dates). Copies observations into
data/runs/dev15c; never touches dev06b. Rule fixed before scoring (back_s = 4 s = one call gap)."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.boundaries import boundaries  # noqa: E402
from k2_bench.memory import _active, snap_starts  # noqa: E402

SRC, OUT, MID = Path("data/runs/dev06b"), Path("data/runs/dev15c"), "qwen35_4b_mlx4"
ENC = Path("data/runs/devmac02/clip_l14")
meta = json.loads((SRC / "meta.json").read_text())
meta.update(run_id="dev15c", models={MID: meta["models"][MID]},
            note="E15c: dev06b memory, starts snapped to CLIP prediction-error boundaries within 4 s")
(OUT / MID).mkdir(parents=True, exist_ok=True)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
shutil.copytree(SRC / "gate", OUT / "gate", dirs_exist_ok=True)
moved = total = 0
for vid in meta["videos"]:
    for suf in (".jsonl", ".aligned.jsonl"):
        shutil.copy2(SRC / MID / f"{vid}{suf}", OUT / MID / f"{vid}{suf}")
    rows = [r for r in map(json.loads, open(ENC / f"{vid}.jsonl")) if "emb_i" in r]
    e = np.load(ENC / f"{vid}.emb.npy").astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    cuts = boundaries(np.array([r["t"] for r in rows]), e[[r["emb_i"] for r in rows]], w=2.0, z=3.0)
    mem = json.loads((SRC / MID / f"{vid}.memory.json").read_text())
    for k, segs in mem["tracks"].items():
        new = snap_starts(segs, cuts.tolist())
        moved += sum(a["t_start"] != b["t_start"] for a, b in zip(segs, new)); total += len(segs) - 1
        mem["tracks"][k] = new
    st = mem["tracks"].get("food") or []
    mem["transitions"] = [{"t": b["t_start"], "before": a["text"], "after": b["text"],
                           "during": _active(mem["tracks"].get("action", []), b["t_start"])}
                          for a, b in zip(st, st[1:])]
    mem["cuts"] = cuts.tolist()
    (OUT / MID / f"{vid}.memory.json").write_text(json.dumps(mem, indent=1))
print(f"starts moved back to a vision boundary: {moved} of {total}")
