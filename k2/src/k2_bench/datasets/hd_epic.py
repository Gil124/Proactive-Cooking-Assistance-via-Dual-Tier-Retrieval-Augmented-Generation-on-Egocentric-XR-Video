"""HD-EPIC (Perrett et al., CVPR 2025): videos, narrated action segments, verb / noun classes, object movements.

Annotations: data/datasets/hd_epic/annotations (github.com/hd-epic/hd-epic-annotations). The narrations pickle is a
pandas DataFrame, read with an allow-list unpickler (only pandas / numpy data classes) and cached as JSON.
Videos: data/datasets/hd_epic/Videos/Pxx/<video_id>.mp4 (scripts/hd_epic_fetch.sh).
"""
import json
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "data" / "datasets" / "hd_epic"
ANN = ROOT / "annotations"
_CACHE = ROOT / "narrations.json"


class _SafeUnpickler(pickle.Unpickler):
    ALLOWED = {("pandas.core.frame", "DataFrame"), ("pandas.core.internals.managers", "BlockManager"),
               ("pandas._libs.internals", "_unpickle_block"), ("pandas.core.indexes.base", "_new_Index"),
               ("pandas.core.indexes.base", "Index"), ("pandas.core.indexes.range", "RangeIndex"),
               ("numpy", "ndarray"), ("numpy", "dtype"), ("numpy._core.multiarray", "_reconstruct"),
               ("numpy.core.multiarray", "_reconstruct"), ("numpy._core.numeric", "_frombuffer"),
               ("numpy.core.numeric", "_frombuffer"), ("builtins", "slice")}

    def find_class(self, module, name):
        if (module, name) in self.ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"blocked: {module}.{name}")


def narrations() -> list[dict]:
    """All narrated action segments: video_id, start / end (s), narration, verbs, nouns, verb / noun classes."""
    if not _CACHE.exists():
        with open(ANN / "narrations-and-action-segments" / "HD_EPIC_Narrations.pkl", "rb") as f:
            df = _SafeUnpickler(f).load()
        df.reset_index().to_json(_CACHE, orient="records", default_handler=str)
    return json.loads(_CACHE.read_text())


def video_path(vid: str) -> Path:
    return ROOT / "Videos" / vid.split("-")[0] / f"{vid}.mp4"


def videos(participant: str) -> list[str]:
    return sorted(p.stem for p in (ROOT / "Videos" / participant).glob("*.mp4"))
