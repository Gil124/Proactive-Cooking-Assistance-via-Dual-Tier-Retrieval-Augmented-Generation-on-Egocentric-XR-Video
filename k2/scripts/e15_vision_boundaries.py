"""E15: boundaries from image embeddings alone (no VLM), offline on E04's stored embeddings.

Rules, all causal (they use only frames up to t, plus a 1 s look-ahead to confirm a local
extremum, i.e. 1 s of delay):
  e04      K2's scene track as in E04 (consecutive cosine vs running median, memory.py)
  minsim   StreamForest-style [T39]: similarity of frame t to the mean of the past `w` s;
           boundary at a local minimum that sits `m` MADs below the median of the past 60 s
  prederr  On-GEBD-style [T29]: prediction = mean of the past `w` s; error = 1 - cos;
           boundary at a local peak whose z-score against the past 60 s exceeds `z`
Minimum 4 s between boundaries. Scored as E04: F1 at ±2 / ±5 s against gold step starts,
chance = the rule's own boundaries shifted circularly within each video (200 shifts).
The parameter grid is small and reported in full (tuned and scored on dev: optimistic).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench import segments  # noqa: E402
from k2_bench.metrics import _hits  # noqa: E402

RUN = Path("data/runs/devmac02")
VIDEOS = json.loads((RUN / "meta.json").read_text())["videos"]
GOLD = segments.load()
TOLS = (2.0, 5.0)
rng0 = 0


def load(mid, vid):
    rows = [json.loads(line) for line in open(RUN / mid / f"{vid}.jsonl")]
    rows = [r for r in rows if "emb_i" in r]
    e = np.load(RUN / mid / f"{vid}.emb.npy").astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    return np.array([r["t"] for r in rows]), e[[r["emb_i"] for r in rows]]


def past_mean(t, e, i, w):
    j = np.searchsorted(t, t[i] - w)
    if j >= i:
        return None
    m = e[j:i].mean(0)
    return m / (np.linalg.norm(m) + 1e-8)


def signal(t, e, w):
    s = np.full(len(t), np.nan)
    for i in range(1, len(t)):
        m = past_mean(t, e, i, w)
        if m is not None:
            s[i] = float(e[i] @ m)
    return s


def pick(t, score, thresh_fn, lower, gap=4.0, look=1.0):
    """Local extrema of score (minima if lower) that pass a causal adaptive threshold."""
    out = []
    for i in range(len(t)):
        if np.isnan(score[i]):
            continue
        k0, k1 = np.searchsorted(t, t[i] - look), np.searchsorted(t, t[i] + look, "right")
        win = score[k0:k1]
        win = win[~np.isnan(win)]
        ext = score[i] == (win.min() if lower else win.max())
        h0 = np.searchsorted(t, t[i] - 60)
        hist = score[h0:i]
        hist = hist[~np.isnan(hist)]
        if ext and len(hist) >= 10 and thresh_fn(score[i], hist) and (not out or t[i] - out[-1] >= gap):
            out.append(t[i])
    return np.array(out)


def rule_minsim(t, e, w, m):
    s = signal(t, e, w)
    return pick(t, s, lambda x, h: x < np.median(h) - m * (np.median(np.abs(h - np.median(h))) + 1e-6), True)


def rule_prederr(t, e, w, z):
    err = 1 - signal(t, e, w)
    return pick(t, err, lambda x, h: (x - h.mean()) / (h.std() + 1e-6) > z, False)


def rule_e04(mid, vid):
    mem = json.loads((RUN / mid / f"{vid}.memory.json").read_text())
    return np.array([s["t_start"] for s in mem["tracks"].get("scene", [])[1:]])


def score(bounds_by_vid, ends):
    rng = np.random.default_rng(rng0)
    res = {}
    for tol in TOLS:
        hg = hb = cg = cb = ng = nb = 0
        for vid, b in bounds_by_vid.items():
            g = np.array([s["t_start"] for s in GOLD.get(vid, [])[1:] if s["t_start"] <= ends[vid]])
            ng += len(g); nb += len(b)
            a, c = _hits(b, g, tol); hg += a; hb += c
            for sh in rng.uniform(0, ends[vid], 200):
                a, c = _hits((b + sh) % ends[vid], g, tol); cg += a / 200; cb += c / 200
        f = lambda g_, b_: (2 * (b_ / nb) * (g_ / ng) / ((b_ / nb) + (g_ / ng))) if g_ and b_ else 0.0
        res[tol] = (f(hg, hb), f(cg, cb), g_rate := hg / ng, hb / nb if nb else 0)
    minutes = sum(ends.values()) / 60
    return res, sum(len(b) for b in bounds_by_vid.values()) / minutes


print("| Encoder | Rule | Boundaries / min | F1 ±2 s (chance) | F1 ±5 s (chance) | Margin ±5 s |")
print("|---|---|---|---|---|---|")
for mid in ("clip_l14", "siglip2_so400m", "dinov2_l14"):
    data = {v: load(mid, v) for v in VIDEOS}
    ends = {v: float(data[v][0][-1]) for v in VIDEOS}
    rules = {"e04 (as in E04)": {v: rule_e04(mid, v) for v in VIDEOS}}
    for w in (2.0, 4.0):
        for m in (2.0, 3.0):
            rules[f"minsim w={w:g}s m={m:g}"] = {v: rule_minsim(*data[v], w, m) for v in VIDEOS}
        for z in (2.0, 3.0):
            rules[f"prederr w={w:g}s z={z:g}"] = {v: rule_prederr(*data[v], w, z) for v in VIDEOS}
    for name, b in rules.items():
        res, bpm = score(b, ends)
        print(f"| {mid} | {name} | {bpm:.1f} | {res[2.0][0]:.2f} ({res[2.0][1]:.2f}) | "
              f"{res[5.0][0]:.2f} ({res[5.0][1]:.2f}) | {res[5.0][0] - res[5.0][1]:+.2f} |", flush=True)
