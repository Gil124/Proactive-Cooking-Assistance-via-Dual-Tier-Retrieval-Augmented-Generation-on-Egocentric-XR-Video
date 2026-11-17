"""
Non-learned floor (Notes/13, "Non-learned baselines"). Every model must beat it.

K2 side: colour and texture measures on the centre crop (no localiser yet):
  brown  share of brown pixels      gloss  share of specular highlights
  edges  edge density (texture)
Fusion turns them into K1 labels with fixed rules (config/fusion_vocab.yaml floor_rules).
"""

from __future__ import annotations

import cv2
import numpy as np

from k2_bench.models.base import Observation, Observer


class ColourFloor(Observer):
    def observe(self, frame_rgb: np.ndarray) -> Observation:
        h, w = frame_rgb.shape[:2]
        crop = frame_rgb[h // 4: 3 * h // 4, w // 4: 3 * w // 4]
        hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV)
        hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        brown = ((hue >= 5) & (hue <= 20) & (sat > 90) & (val > 40) & (val < 170)).mean()
        gloss = ((val > 240) & (sat < 40)).mean()
        edges = (cv2.Canny(cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY), 60, 150) > 0).mean()
        return Observation(measures={"brown": round(float(brown), 4),
                                     "gloss": round(float(gloss), 4),
                                     "edges": round(float(edges), 4)})
