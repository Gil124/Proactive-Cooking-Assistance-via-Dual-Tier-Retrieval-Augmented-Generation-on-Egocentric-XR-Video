"""E39: 1 fps light-model features for the CaptainCook4D recordings outside the two egg recipes.

Same encoder and normalisation as data/emb1 (E15e --uniform), frames decoded at 1 fps directly
(the dev files take every 4th frame of a 4 fps decode; for training data the offset does not
matter). Writes data/emb1/{encoder}/{recording}.npz (t, e, ms); skips files that exist and
recordings whose video is not downloaded yet, so it can run beside the download and be rerun.
Usage: uv run --extra light python scripts/e39_embed.py [encoder] [--device mps]
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.models import load_model  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("encoder", nargs="?", default="eupe_vitb16")
ap.add_argument("--device", default="mps")
args = ap.parse_args()
ann = json.loads((captaincook4d.OUT / "annotations" / "complete_step_annotations.json").read_text())
eggs = set(captaincook4d._cfg()["activities"])
rids = sorted(r for r, rec in ann.items() if rec["activity_name"] not in eggs)
model = load_model(args.encoder, args.device)
done = 0
for rid in rids:
    src = captaincook4d.video_path(rid)
    dest = Path("data/emb1") / args.encoder / f"{rid}.npz"
    if dest.exists() or not src.exists():
        continue
    ts, es, ms = [], [], []
    try:
        for t, frame in sample_frames(src, 1.0):
            t0 = time.perf_counter()
            es.append(model.observe(frame).emb)
            ms.append((time.perf_counter() - t0) * 1000)
            ts.append(t)
    except Exception as e:  # a truncated download: skip, a rerun picks it up
        print(rid, "failed", e, flush=True)
        continue
    dest.parent.mkdir(parents=True, exist_ok=True)
    np.savez(dest, t=np.array(ts), e=np.array(es), ms=np.array(ms))
    done += 1
    print(args.encoder, rid, len(ts), f"{np.median(ms):.0f} ms", flush=True)
print("embedded", done, flush=True)
