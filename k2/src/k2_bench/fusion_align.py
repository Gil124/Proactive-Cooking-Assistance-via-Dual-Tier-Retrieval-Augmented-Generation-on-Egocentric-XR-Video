"""
Fusion side: align K2 observations with K1's vocabulary (Notes/04 §4.8). K2 never runs this.

Per observation type:
  text (VLM)        sentence similarity of K2's words to each K1 label's descriptions
  embedding (CLIP…) the same model's text side embeds each K1 label's descriptions;
                    cosine × the model's logit scale → softmax (the "match" of propose–match)
  measures (floor)  fixed rules
A K1 label then follows the last aligned observation, changing after `smooth_k` agreeing
ones. Writes data/runs/{run}/{model}/{video}.aligned.jsonl, one row per sampled frame:
  t, egg {label, probs}, action {label, probs}, k1_egg (smoothed)
This is the evaluation's stand-in for Fusion's alignment; Fusion proper is built later.
"""

from __future__ import annotations

import json

import numpy as np

from k2_bench import textenc
from k2_bench.models import load_model, registry
from k2_bench.paths import load_config

TEXT_SCALE = 20.0  # sentence-similarity → softmax temperature; fixed, not tuned


class Smoother:
    def __init__(self, k: int):
        self.k, self.current, self.cand, self.count = k, "unknown", None, 0

    def update(self, label: str) -> str:
        label = "unknown" if label == "none" else label
        if label == self.current:
            self.cand, self.count = None, 0
        elif label == self.cand:
            self.count += 1
            if self.count >= self.k:
                self.current, self.cand, self.count = label, None, 0
        else:
            self.cand, self.count = label, 1
            if self.k <= 1:
                self.current = label
        return self.current


def _softmax(x: np.ndarray) -> np.ndarray:
    z = np.exp(x - x.max(-1, keepdims=True))
    return z / z.sum(-1, keepdims=True)


def _label_matrix(embed_fn, labels: dict[str, list[str]]) -> np.ndarray:
    """One unit vector per K1 label: mean of its descriptions' embeddings."""
    rows = []
    for descs in labels.values():
        e = embed_fn(descs).mean(0)
        rows.append(e / (np.linalg.norm(e) + 1e-8))
    return np.stack(rows)


def _pack(names: list[str], probs: np.ndarray) -> dict:
    i = int(np.argmax(probs))
    return {"label": names[i], "probs": {n: round(float(p), 4) for n, p in zip(names, probs)}}


def _floor_egg(measures: dict, rules: dict) -> dict:
    if measures["brown"] > rules["scorched_if_brown_above"]:
        lab = "scorched"
    elif measures["gloss"] > rules["liquid_if_gloss_above"]:
        lab = "liquid"
    elif measures["edges"] > rules["coagulating_if_edges_above"]:
        lab = "coagulating"
    else:
        lab = "solid"
    return {"label": lab, "probs": {lab: 1.0}}


class Aligner:
    """Built once per model; aligns every video of a run."""

    def __init__(self, model_id: str, device: str):
        self.vocab = load_config("fusion_vocab")
        self.tasks = {t: cfg["labels"] for t, cfg in self.vocab["tasks"].items()}
        self.encoder = None
        spec = registry().get(model_id, {})
        if "encoders:" in spec.get("impl", "") and "Dino" not in spec["impl"]:
            self.encoder = load_model(model_id, device)  # its text side aligns its embeddings
            self.img_label = {t: _label_matrix(self.encoder.embed_text, labs)
                              for t, labs in self.tasks.items()}
        text_fn = lambda d: textenc.embed(d, self.vocab["text_encoder"])  # noqa: E731
        self.txt_label = {t: _label_matrix(text_fn, labs) for t, labs in self.tasks.items()}
        self._cache: dict[str, np.ndarray] = {}

    def _from_text(self, text: dict) -> dict:
        out = {}
        sources = {"egg": text.get("food", ""), "action": text.get("action", "")}
        for task, s in sources.items():
            if s:
                if s not in self._cache:
                    self._cache[s] = textenc.embed([s], self.vocab["text_encoder"])[0]
                v = self._cache[s]
                out[task] = _pack(list(self.tasks[task]),
                                  _softmax(TEXT_SCALE * (self.txt_label[task] @ v)))
        return out

    def _from_emb(self, emb: np.ndarray) -> dict:
        v = emb / (np.linalg.norm(emb) + 1e-8)
        scale = getattr(self.encoder, "logit_scale", 100.0)
        return {t: _pack(list(self.tasks[t]), _softmax(scale * (m @ v)))
                for t, m in self.img_label.items()}

    def align_video(self, model_dir, vid: str) -> None:
        rows = [json.loads(line) for line in open(model_dir / f"{vid}.jsonl")]
        emb_path = model_dir / f"{vid}.emb.npy"
        embs = np.load(emb_path).astype(np.float32) if emb_path.exists() else None
        smoother = Smoother(self.vocab["smooth_k"])
        last: dict = {}
        with open(model_dir / f"{vid}.aligned.jsonl", "w") as f:
            for r in rows:
                if r.get("called"):
                    obs = r.get("obs", {})
                    if "text" in obs:
                        last = {**last, **self._from_text(obs["text"])}  # a missing field holds
                    elif "emb_i" in r and self.encoder is not None:
                        last = self._from_emb(embs[r["emb_i"]])
                    elif "measures" in obs:
                        last = {"egg": _floor_egg(obs["measures"], self.vocab["floor_rules"])}
                    if "egg" in last:
                        smoother.update(last["egg"]["label"])
                f.write(json.dumps({"t": r["t"], **last, "k1_egg": smoother.current}) + "\n")
