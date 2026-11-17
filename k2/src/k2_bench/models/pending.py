"""Registry entries whose adapter cannot run yet. Each says why, so `k2 run` can skip it."""

from k2_bench.models.base import ModelNotAvailable, Observer


class _Pending(Observer):
    reason = "adapter not written yet"

    def __init__(self, spec: dict, device: str):
        raise ModelNotAvailable(f"{spec['id']}: {self.reason}")


class FeatureProbe(_Pending):
    reason = ("Fusion-side learned alignment of K2 embeddings; needs egg-state gold on dev "
              "(Notes/12 bias controls)")


class VidOSC(_Pending):
    reason = "adapter not written yet (facebookresearch/VidOSC; runs on CUDA)"


class Dart(_Pending):
    reason = "needs CUDA + TensorRT (the 5090)"
