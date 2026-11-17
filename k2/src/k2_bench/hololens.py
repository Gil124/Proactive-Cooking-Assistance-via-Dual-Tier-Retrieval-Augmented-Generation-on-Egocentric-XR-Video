"""CaptainCook4D HoloLens 2 pose files (E28, Notes/20), loaded safely.

The release ships Python pickles; a pickle can run code when loaded, so only numpy arrays and
the capture tool's `unpack_si` record (replaced by a plain stub) are allowed.
"""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np

ROOT = Path("data/datasets/hololens")


class _Record:
    """Stand-in for hl2ss.unpack_si: keeps whatever state it is given."""

    def __init__(self, *a, **k):
        self.args = a

    def __setstate__(self, state):
        self.state = state


class _SafeUnpickler(pickle.Unpickler):
    ALLOWED = {("numpy.core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "_reconstruct"),
               ("numpy", "ndarray"), ("numpy", "dtype"), ("builtins", "bytearray")}

    def find_class(self, module, name):
        if (module, name) in self.ALLOWED:
            mod = module.replace("numpy.core", "numpy._core") if module.startswith("numpy.core") \
                else module
            try:
                return super().find_class(mod, name)
            except ModuleNotFoundError:
                return super().find_class(module, name)
        if name == "unpack_si":
            return _Record
        raise pickle.UnpicklingError(f"blocked: {module}.{name}")


def load(vid: str, stream: str):
    with open(ROOT / vid / f"{stream}.pkl", "rb") as f:
        return _SafeUnpickler(f).load()
