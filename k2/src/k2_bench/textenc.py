"""Small sentence encoder (mean-pooled MiniLM), used to compare short descriptions."""

from __future__ import annotations

from functools import cache

import numpy as np


@cache
def _load(hf_id: str):
    import torch
    from transformers import AutoModel, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(hf_id)
    model = AutoModel.from_pretrained(hf_id).eval()
    return tok, model, torch


def embed(texts: list[str], hf_id: str) -> np.ndarray:
    """Unit-norm sentence embeddings, one row per text."""
    tok, model, torch = _load(hf_id)
    out = []
    for i in range(0, len(texts), 256):
        batch = tok(texts[i: i + 256], padding=True, truncation=True, max_length=64,
                    return_tensors="pt")
        with torch.no_grad():
            h = model(**batch).last_hidden_state
        mask = batch["attention_mask"].unsqueeze(-1).float()
        e = (h * mask).sum(1) / mask.sum(1).clamp(min=1)
        out.append(torch.nn.functional.normalize(e, dim=-1).numpy())
    return np.concatenate(out) if out else np.zeros((0, 384), np.float32)
