"""E19: per-frame cost of candidate light models on the CPU (Mac CPU as an indicative stand-in
for a phone-class chip): 50 kept frames of 16_10, median ms. Usage:
  uv run --extra light python scripts/e19_cpu_cost.py"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, "src")
from k2_bench.models import load_model  # noqa: E402
from k2_bench.models.encoders import HFDinoEncoder  # noqa: E402

torch.set_num_threads(4)
files = sorted(Path("data/keyframes/16_10").glob("*.jpg"))[:50]
imgs = [np.asarray(Image.open(f).convert("RGB")) for f in files]
models = {"dinov2_small (today's gate)": lambda: HFDinoEncoder(
              {"checkpoint": {"hf_id": "facebook/dinov2-small"}}, "cpu"),
          "eupe_vits16": lambda: load_model("eupe_vits16", "cpu"),
          "eupe_vitb16": lambda: load_model("eupe_vitb16", "cpu"),
          "clip_l14": lambda: load_model("clip_l14", "cpu"),
          "cradio4_so400m": lambda: load_model("cradio4_so400m", "cpu")}
print("| Light model | CPU ms / frame (median of 50, 4 threads) |\n|---|---|")
for name, make in models.items():
    try:
        m = make()
        m.observe(imgs[0])
        ms = []
        for im in imgs:
            t0 = time.perf_counter()
            m.observe(im)
            ms.append((time.perf_counter() - t0) * 1000)
        print(f"| {name} | {np.median(ms):.0f} |", flush=True)
        del m
    except Exception as e:
        print(f"| {name} | failed: {type(e).__name__}: {e} |", flush=True)
