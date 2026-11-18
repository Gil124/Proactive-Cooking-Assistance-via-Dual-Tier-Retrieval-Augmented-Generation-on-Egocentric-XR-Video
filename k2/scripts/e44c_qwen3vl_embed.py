"""E44c (2): 1 fps features from Qwen3-VL-Embedding-2B [T183] (sentence-transformers, MPS). No API.

Loaded through sentence-transformers' own modules (Transformer → last-token pooling → normalize, as the
repo's modules.json); the repo's `scripts/` wrapper is not executed. Images with the default prompt
("Represent the user's input."). Frames as data/emb1 dev files (every 4th frame of a 4 fps decode).
Writes data/emb1/qwen3vl_emb2b/{video}.npz (t, e, ms).
Usage: uv run python scripts/e44c_qwen3vl_embed.py [--smoke]
"""
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
OUT = Path("data/emb1/qwen3vl_emb2b")
MODEL = "Qwen/Qwen3-VL-Embedding-2B"


def load():
    import torch
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL, device="mps", model_kwargs={"torch_dtype": torch.float16})


def main():
    smoke = "--smoke" in sys.argv
    model = load()
    OUT.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        dest = OUT / f"{v}.npz"
        if dest.exists() and not smoke:
            continue
        ts, es, ms = [], [], []
        for k, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(v), 4.0)):
            if k % 4:
                continue
            t0 = time.perf_counter()
            e = model.encode([Image.fromarray(frame)], convert_to_numpy=True)[0]
            ms.append((time.perf_counter() - t0) * 1000)
            ts.append(t)
            es.append(e)
            if smoke and len(ts) == 10:
                print(frame.shape, e.shape, float(np.linalg.norm(e)), [f"{x:.0f}" for x in ms])
                return
        np.savez(dest, t=np.array(ts), e=np.stack(es).astype(np.float16), ms=np.array(ms))
        print(v, len(ts), f"{np.median(ms):.0f} ms", flush=True)


if __name__ == "__main__":
    main()
