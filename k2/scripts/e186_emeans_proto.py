"""E186: how each thing's appearance is summarised, e-means style (k2/EXPERIMENTS.md E186). CPU only, no API.

E184's replay (dev21n registry, the author's 78 same / 11 different sightings), with four prototypes per thing: the plain
mean of earlier sightings (E184), the last sighting only, and the e-means update (arXiv:2611.09501: exponential moving
averages of each cluster's count and sum, centroid = sum / count) with γ = 0.8 (primary) and γ = 0.5. Encoder: E184's
primary (`dinov2_l14_hand`). AUROC; wrong links blocked at 95 % of right links kept, and of those the ones the storage
rule keeps. Writes results/understanding/e186_emeans_proto.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e184_anchor_embedding import LAB, M, VIDS, auroc, emb  # noqa: E402
from k2_bench.anchor import STORAGE, SIZES, Registry, attrs_of, head_noun, parse_thing  # noqa: E402

ENC = "dinov2_l14_hand"


def proto(X, idx, kind):
    if kind == "mean":
        return X[idx].mean(0)
    if kind == "last":
        return X[idx[-1]]
    g = {"e-means γ 0.8": 0.8, "e-means γ 0.5": 0.5}[kind]
    n, s = 0.0, np.zeros(X.shape[1], np.float32)
    for i in idx:
        n, s = g * n + (1 - g), g * s + (1 - g) * X[i]
    return s / n


KINDS = ("mean", "last", "e-means γ 0.8", "e-means γ 0.5")


def main():
    rows = []
    for v in VIDS:
        ts, X = emb(ENC, v)
        reg, seen = Registry(menu_state=False), {}
        for line in open(f"data/runs/dev21n/{M}/{v}.jsonl"):
            r = json.loads(line)
            txt = (r.get("obs") or {}).get("text") or {}
            if not r.get("called") or "thing" not in txt:
                continue
            t = r["t"]
            reg.menu(t)
            before = {e.id: (e.last_t, set(e.attrs)) for e in reg.entries}
            e = reg.update(t, txt["thing"])
            if not e:
                continue
            key = next((k for k in LAB if k.startswith(f"{v}|{e.id}|") and abs(float(k.split("|")[2]) - t) < 0.6), None)
            if key and LAB[key] in ("same", "different") and e.id in before and seen.get(e.id):
                kind, k2, state, name = parse_thing(txt["thing"])
                attrs = (head_noun(name)[1] if name else set()) | attrs_of(state)
                last_t, eattrs = before[e.id]
                keep = e.head not in STORAGE or bool((eattrs - SIZES) & (attrs - SIZES)) or t - last_t <= 10
                i = int(np.abs(ts - t).argmin())
                idx = [int(np.abs(ts - u).argmin()) for u in seen[e.id]]
                sims = {}
                for k in KINDS:
                    p = proto(X, idx, k)
                    sims[k] = float(X[i] @ p / (np.linalg.norm(p) + 1e-8))
                rows.append((LAB[key], keep, sims))
            seen.setdefault(e.id, []).append(t)
    same = [r for r in rows if r[0] == "same"]
    diff = [r for r in rows if r[0] == "different"]
    L = ["# E186 — each thing's appearance: plain mean vs last sighting vs e-means running average", "",
         f"{len(same)} right / {len(diff)} wrong links (the author's labels); encoder {ENC}. Objective against one annotator.", "",
         "| Prototype | AUROC | wrong blocked at 95 % right kept | of them kept by the storage rule |", "|---|---|---|---|"]
    res = {}
    for k in KINDS:
        ps, ns = [r[2][k] for r in same], [r[2][k] for r in diff]
        th = np.percentile(ps, 5)
        b = [r for r in diff if r[2][k] < th]
        res[k] = (auroc(ps, ns), len(b), sum(r[1] for r in b))
        L.append(f"| {k} | {res[k][0]:.2f} | {res[k][1]} of {len(diff)} | {res[k][2]} |")
    a, m = res["e-means γ 0.8"], res["mean"]
    ok = a[0] >= m[0] and a[2] >= m[2]
    L += ["", f"Rule (EXPERIMENTS.md E186, fixed before): the e-means running average (γ 0.8) replaces the plain mean if its AUROC is at "
          f"least the mean's ({a[0]:.2f} vs {m[0]:.2f}) and it blocks at least as many wrong links the storage rule keeps ({a[2]} vs {m[2]}): "
          f"{'met' if ok else 'not met'}."]
    Path("results/understanding/e186_emeans_proto.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
