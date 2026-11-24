"""E160: SigLIP 2 text features for the recipes' sub-step texts (k2/EXPERIMENTS.md E160), the retrieval side of
E160a / E160b. The texts are E104's (data/e104_text.npz); the encoder is the one that made data/emb1/siglip2_so400m
(config/models.yaml `siglip2_so400m`, its own text tower, max_length 64). Writes data/e160_siglip_text.npz.
Usage: uv run python scripts/e160_siglip_text.py
"""
import sys

import numpy as np

sys.path.insert(0, "src")
from k2_bench.models import load_model  # noqa: E402

texts = [str(t) for t in np.load("data/e104_text.npz")["texts"]]
m = load_model("siglip2_so400m", "mps")
e = np.stack([np.asarray(m._embed_text([t]).detach().float().cpu()).reshape(-1) for t in texts]).astype(np.float32)
e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
np.savez("data/e160_siglip_text.npz", texts=np.array(texts), e=e)
print(len(texts), "texts", e.shape)
