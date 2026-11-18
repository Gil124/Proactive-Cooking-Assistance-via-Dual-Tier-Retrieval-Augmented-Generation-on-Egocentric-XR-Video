"""E44c (1): 1 fps features from K2's own observer's vision tower (Qwen3.5 4B MLX 4-bit). No API.

Each dev frame goes through the processor and `vision_tower` exactly as in an observer call; the
merged patch features (the tokens the language model receives) are mean-pooled. Frames as
data/emb1 dev files (every 4th frame of a 4 fps decode). Writes data/emb1/qwen35_4b_vis/{video}.npz (t, e, ms).
Usage: uv run python scripts/e44c_qwen_embed.py
"""
import sys
import time
from pathlib import Path

import mlx.core as mx
import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
OUT = Path("data/emb1/qwen35_4b_vis")


def main():
    from mlx_vlm import load
    from mlx_vlm.prompt_utils import apply_chat_template
    from mlx_vlm.utils import prepare_inputs

    model, proc = load("mlx-community/Qwen3.5-4B-MLX-4bit")
    prompt = apply_chat_template(proc, model.config, "x", num_images=1)
    OUT.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        dest = OUT / f"{v}.npz"
        if dest.exists():
            continue
        ts, es, ms = [], [], []
        for k, (t, frame) in enumerate(sample_frames(captaincook4d.video_path(v), 4.0)):
            if k % 4:
                continue
            t0 = time.perf_counter()
            x = prepare_inputs(proc, images=[Image.fromarray(frame)], prompts=[prompt],
                               image_token_index=model.config.image_token_index)
            pv = x["pixel_values"].astype(model.vision_tower.patch_embed.proj.weight.dtype)
            h, _ = model.vision_tower(pv, x["image_grid_thw"])
            e = mx.mean(h.astype(mx.float32), axis=0)
            mx.eval(e)
            ms.append((time.perf_counter() - t0) * 1000)
            ts.append(t)
            es.append(np.array(e))
        np.savez(dest, t=np.array(ts), e=np.stack(es).astype(np.float16), ms=np.array(ms))
        print(v, len(ts), f"{np.median(ms):.0f} ms", flush=True)


if __name__ == "__main__":
    main()
