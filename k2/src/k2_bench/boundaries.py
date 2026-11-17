"""
Boundaries from image embeddings (E15): when the scene changes, without a VLM.

On-GEBD-style [T29]: predict frame t as the mean of the past `w` s of embeddings; error =
1 - cosine; a boundary is a local peak of the error (1 s look-ahead, i.e. 1 s delay) whose
z-score against the past 60 s exceeds `z`, at least `gap` s after the previous boundary.
Causal apart from the look-ahead. E15: F1 ±5 s 0.36-0.39 vs chance 0.19-0.21 on dev.
"""

from __future__ import annotations

import numpy as np


def prediction_error(t: np.ndarray, e: np.ndarray, w: float = 2.0) -> np.ndarray:
    """1 - cos(e_t, mean of the past w seconds); NaN where there is no past."""
    err = np.full(len(t), np.nan)
    for i in range(1, len(t)):
        j = np.searchsorted(t, t[i] - w)
        if j < i:
            m = e[j:i].mean(0)
            err[i] = 1 - float(e[i] @ (m / (np.linalg.norm(m) + 1e-8)))
    return err


def boundaries(t: np.ndarray, e: np.ndarray, w: float = 2.0, z: float = 3.0,
               gap: float = 4.0, look: float = 1.0, history: float = 60.0) -> np.ndarray:
    """Boundary times; e rows L2-normalised, t increasing."""
    err = prediction_error(t, e, w)
    out: list[float] = []
    for i in range(len(t)):
        if np.isnan(err[i]):
            continue
        k0, k1 = np.searchsorted(t, t[i] - look), np.searchsorted(t, t[i] + look, "right")
        win = err[k0:k1]
        hist = err[np.searchsorted(t, t[i] - history):i]
        hist = hist[~np.isnan(hist)]
        if (err[i] == np.nanmax(win) and len(hist) >= 10
                and (err[i] - hist.mean()) / (hist.std() + 1e-6) > z
                and (not out or t[i] - out[-1] >= gap)):
            out.append(float(t[i]))
    return np.array(out)


def score(bounds: dict[str, np.ndarray], ends: dict[str, float], gold: dict[str, list[float]],
          tols=(2.0, 5.0), shifts: int = 200, seed: int = 0) -> dict:
    """Boundary F1 per tolerance and its chance level (own boundaries shifted circularly at
    random within each video), as in E04 / E15. gold: video -> step start times (first excluded)."""
    from k2_bench.metrics import _hits

    rng = np.random.default_rng(seed)
    out = {}
    for tol in tols:
        hg = hb = cg = cb = ng = nb = 0.0
        for vid, b in bounds.items():
            g = np.array([x for x in gold.get(vid, []) if x <= ends[vid]])
            ng += len(g)
            nb += len(b)
            a, c = _hits(b, g, tol)
            hg += a
            hb += c
            for sh in rng.uniform(0, ends[vid], shifts):
                a, c = _hits((b + sh) % ends[vid], g, tol)
                cg += a / shifts
                cb += c / shifts

        def f1(g_, b_):
            return 2 * (b_ / nb) * (g_ / ng) / ((b_ / nb) + (g_ / ng)) if g_ and b_ else 0.0

        out[tol] = {"f1": f1(hg, hb), "chance": f1(cg, cb)}
    out["per_min"] = sum(len(b) for b in bounds.values()) / (sum(ends.values()) / 60)
    return out
