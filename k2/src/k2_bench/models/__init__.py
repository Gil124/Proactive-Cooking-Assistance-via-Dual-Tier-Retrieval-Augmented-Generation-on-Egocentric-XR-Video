from __future__ import annotations

import importlib
from functools import cache

from k2_bench.paths import load_config


@cache
def registry() -> dict[str, dict]:
    models = load_config("models")["models"]
    return {mid: {"id": mid, **spec} for mid, spec in models.items()}


def resolve_ids(ids: tuple[str, ...] | list[str]) -> list[str]:
    reg = registry()
    out: list[str] = []
    for mid in ids:
        if mid == "minimum":
            out += [m for m, spec in reg.items() if spec.get("minimum")]
        elif mid in reg:
            out.append(mid)
        else:
            raise KeyError(f"{mid}: not in config/models.yaml")
    return list(dict.fromkeys(out))


def load_model(model_id: str, device: str):
    spec = registry()[model_id]
    module, cls = spec["impl"].split(":")
    return getattr(importlib.import_module(module), cls)(spec, device)
