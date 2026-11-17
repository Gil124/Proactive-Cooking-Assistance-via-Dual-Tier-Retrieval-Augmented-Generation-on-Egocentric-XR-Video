"""Gold segments in the one K2 format (video_id, entity_id, label, t_start, t_end)."""

from __future__ import annotations

import csv
from functools import cache

from k2_bench.paths import DATASETS


@cache
def load(dataset: str = "captaincook4d") -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    with open(DATASETS / dataset / "segments.csv") as f:
        for row in csv.DictReader(f):
            row["t_start"], row["t_end"] = float(row["t_start"]), float(row["t_end"])
            out.setdefault(row["video_id"], []).append(row)
    for segs in out.values():
        segs.sort(key=lambda r: r["t_start"])
    return out


def at(video_id: str, t: float, entity: str = "action") -> dict | None:
    """Gold segment covering time t, or None (between steps)."""
    for seg in load().get(video_id, []):
        if seg["entity_id"] == entity and seg["t_start"] <= t < seg["t_end"]:
            return seg
    return None
