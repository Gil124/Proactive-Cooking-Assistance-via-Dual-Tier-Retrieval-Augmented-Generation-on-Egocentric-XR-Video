"""E37b: can a tiny verb head on K2's 1 fps encoder features name the action? (no VLM, no API)

Features: data/emb1/{encoder}/{vid}.npz (uniform 1 fps, E15e). A window ending at t = the
last W frames concatenated (Bagad & Zisserman [T84]: concatenation keeps order, mean-pooling
loses it) or mean-pooled. Label: the verb family (scripts/e31_recall.py FAMILIES) of the gold
step active at t; windows outside steps are "none". Logistic regression, leave-one-video-out
over the 14 dev videos (same two recipes in train and test: an optimistic split, noted).
Compared with the VLM: the verb family of the 4B's ACTION note at its calls inside steps.
Writes results/e37_verb_head.md.
Usage: uv run python scripts/e37_verb_head.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench import segments  # noqa: E402
from e31_recall import families, verb_family  # noqa: E402

gold = segments.load()
videos = json.loads(Path("data/runs/dev06b/meta.json").read_text())["videos"]


def label_at(vid, t):
    for g in gold.get(vid, []):
        if g["entity_id"] == "action" and g["t_start"] <= t < g["t_end"]:
            return verb_family(g["source_label"].split("-")[0]) or "other"
    return "none"


def windows(enc, vid, w, pool):
    z = np.load(f"data/emb1/{enc}/{vid}.npz")
    t, e = z["t"], z["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    X, y, ts = [], [], []
    for i in range(w - 1, len(t)):
        win = e[i - w + 1: i + 1]
        X.append(win.mean(0) if pool == "mean" else win.reshape(-1))
        y.append(label_at(vid, float(t[i])))
        ts.append(float(t[i]))
    return np.array(X), np.array(y), ts


def evaluate(enc, w, pool):
    data = {v: windows(enc, v, w, pool) for v in videos}
    top1 = top3 = n = 0
    per = Counter()
    per_n = Counter()
    for test in videos:
        Xtr = np.concatenate([data[v][0] for v in videos if v != test])
        ytr = np.concatenate([data[v][1] for v in videos if v != test])
        sc = StandardScaler().fit(Xtr)
        clf = LogisticRegression(max_iter=300, C=0.05, class_weight="balanced")
        clf.fit(sc.transform(Xtr), ytr)
        Xte, yte, _ = data[test]
        P = clf.predict_proba(sc.transform(Xte))
        cls = clf.classes_
        for p, yt in zip(P, yte):
            if yt in ("none", "other"):
                continue
            order = cls[np.argsort(-p)]
            n += 1
            top1 += order[0] == yt
            top3 += yt in order[:3]
            per_n[yt] += 1
            per[yt] += order[0] == yt
    return top1 / n, top3 / n, n, {k: per[k] / per_n[k] for k in per_n}


def vlm_baseline(run="dev21c", mid="qwen35_4b_mlx4"):
    hit = n = 0
    for vid in videos:
        for r in map(json.loads, open(f"data/runs/{run}/{mid}/{vid}.jsonl")):
            if not r.get("called") or not r.get("obs"):
                continue
            y = label_at(vid, r["t"])
            if y in ("none", "other"):
                continue
            n += 1
            hit += y in families((r["obs"].get("text") or {}).get("action", ""))
    return hit / n, n


rows = []
for enc in ["eupe_vitb16", "dinov2_l14", "siglip2_so400m", "vjepa21_vitl"]:
    if not Path(f"data/emb1/{enc}").exists():
        continue
    for w, pool in [(1, "concat"), (4, "mean"), (4, "concat")]:
        a1, a3, n, per = evaluate(enc, w, pool)
        rows.append((enc, w, pool, a1, a3, n, per))
        print(enc, w, pool, f"top1 {a1:.0%} top3 {a3:.0%} n {n}", flush=True)
vb, vn = vlm_baseline()
lines = ["# E37b — a verb head on 1 fps encoder features", "",
         "Leave-one-video-out on the 14 dev videos (2 recipes: optimistic). Windows inside gold "
         "steps; label = verb family of the step. Chance (always the most common family) and the "
         "4B's ACTION note at its calls (dev21c) for comparison.", "",
         "| Encoder | Frames | Pooling | Top-1 | Top-3 | Windows |", "|---|---|---|---|---|---|"]
lines += [f"| {e} | {w} | {p} | **{a:.0%}** | {b:.0%} | {n} |" for e, w, p, a, b, n, _ in rows]
best = max(rows, key=lambda r: r[3])
lines += ["", f"4B ACTION note names the step's verb family at {vb:.0%} of {vn} calls inside steps.",
          f"Best head per family ({best[0]}, {best[1]} frames, {best[2]}): " +
          ", ".join(f"{k} {v:.0%}" for k, v in sorted(best[6].items()))]
Path("results/e37_verb_head.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[-2:]))
