"""
K2 observers. A model looks at one frame and reports what it sees in its own terms:

    observe(frame) -> Observation(text={field: answer}, emb=vector, measures={name: value})

K2 does not know K1 (Notes/04 §4.7, decided 2026-10-25): no recipe, no expected state, no
K1 label names. Mapping observations to K1 is Fusion's job (k2_bench.fusion_align).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Observation:
    text: dict[str, str] = field(default_factory=dict)       # VLMs: answers in their own words
    emb: np.ndarray | None = None                             # encoders: image embedding
    measures: dict[str, float] = field(default_factory=dict)  # non-learned floor


class ModelNotAvailable(RuntimeError):
    """The model cannot run here (needs CUDA, a trained probe, or an adapter)."""


class Observer:
    def __init__(self, spec: dict, device: str):
        self.spec = spec
        self.device = device

    def observe(self, frame_rgb: np.ndarray) -> Observation:
        raise NotImplementedError

    def info(self) -> dict:
        return {"checkpoint": self.spec.get("checkpoint")}
