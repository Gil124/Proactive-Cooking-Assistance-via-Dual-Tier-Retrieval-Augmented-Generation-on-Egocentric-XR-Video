"""E184: would an image embedding stored with each thing catch the registry's wrong links? (k2/EXPERIMENTS.md E184)
CPU only, no VLM, no API.

Replays dev21n's registry (arm B, as e21c_counterfactual.py) on the 3 videos the author audited. Each thing keeps the
embeddings of the seconds it was seen in (AMEGO-style, T75: an averaged appearance per object). At each sighting the
author labelled (data/author/anchor_dev21n.json: same 78 / different 11), appearance similarity = cosine between the
embedding of that second and the mean of the thing's earlier sightings. Encoders (stored per-second embeddings,
data/emb1): primary `dinov2_l14_hand` (the hand-object crop when a hand box was found, else the whole frame, as E41),
reported `dinov2_l14` (whole frame) and `siglip2_so400m`. AUROC same vs different; at the threshold that keeps 95 % of
the same links, how many different links are blocked, and how many of those the storage rule (E21c) missed.
Writes results/understanding/e184_anchor_embedding.md.
Usage: uv run python scripts/e184_anchor_embedding.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.anchor import STORAGE, SIZES, Registry, attrs_of, head_noun, parse_thing  # noqa: E402

LAB = json.load(open("data/author/anchor_dev21n.json"))
M, VIDS = "qwen35_4b_mlx4", ("22_137", "16_44", "22_26")
ENCS = ("dinov2_l14_hand", "dinov2_l14", "siglip2_so400m")


def emb(enc, v):
    z = np.load(f"data/emb1/{enc}/{v}.npz")
    e = z["e"].astype(np.float32)
    if enc.endswith("_hand"):  # no hand box found: the whole frame instead
        f = np.load(f"data/emb1/dinov2_l14/{v}.npz")["e"].astype(np.float32)
        e = np.where(z["found"][:, None].astype(bool), e, f[: len(e)])
    return z["t"], e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-8)


def auroc(pos, neg):
    return np.mean([(p > n) + 0.5 * (p == n) for p in pos for n in neg])


def main():
    rows = []  # (label, storage_rule_keeps, {enc: similarity})
    for v in VIDS:
        E = {enc: emb(enc, v) for enc in ENCS}
        reg = Registry(menu_state=False)
        seen = {}  # id -> list of times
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
                sim = {}
                for enc, (ts, X) in E.items():
                    i = int(np.abs(ts - t).argmin())
                    prev = X[[int(np.abs(ts - u).argmin()) for u in seen[e.id]]].mean(0)
                    sim[enc] = float(X[i] @ prev / (np.linalg.norm(prev) + 1e-8))
                rows.append((LAB[key], keep, sim, f"{v} {e.id} {t:.0f}s"))
            seen.setdefault(e.id, []).append(t)
    same = [r for r in rows if r[0] == "same"]
    diff = [r for r in rows if r[0] == "different"]
    L = ["# E184 — an image embedding per thing: does appearance separate the registry's right and wrong links?", "",
         f"3 audited dev videos; {len(same)} sightings the author marked *same*, {len(diff)} *different* (with an earlier sighting "
         "to compare against). Similarity = cosine to the mean embedding of the thing's earlier sightings. Objective against one annotator.", "",
         "| Encoder | AUROC | median sim same / different | blocked at 95 % same kept | of them missed by the storage rule |", "|---|---|---|---|---|"]
    res = {}
    for enc in ENCS:
        ps, ns = [r[2][enc] for r in same], [r[2][enc] for r in diff]
        th = np.percentile(ps, 5)
        blocked = [r for r in diff if r[2][enc] < th]
        extra = [r for r in blocked if r[1]]
        res[enc] = (auroc(ps, ns), len(blocked), len(extra))
        L.append(f"| {enc}{' (primary)' if enc == ENCS[0] else ''} | {res[enc][0]:.2f} | {np.median(ps):.2f} / {np.median(ns):.2f} | "
                 f"{len(blocked)} of {len(diff)} | {len(extra)} of {sum(r[1] for r in diff)} |")
    th = np.percentile([r[2][ENCS[0]] for r in same], 5)
    both = lambda r: r[1] and r[2][ENCS[0]] >= th  # noqa: E731
    L += ["", f"Storage rule + appearance (primary): keeps {sum(both(r) for r in same)} of {len(same)} right links "
          f"(storage rule alone {sum(r[1] for r in same)}), blocks {sum(not both(r) for r in diff)} of {len(diff)} wrong links "
          f"(storage rule alone {sum(not r[1] for r in diff)})."]
    L += ["", "Wrong links (author: different):", ""] + [f"- {r[3]}: storage rule {'kept' if r[1] else 'blocked'}; "
                                                         + ", ".join(f"{k} {x:.2f}" for k, x in r[2].items()) for r in diff]
    a, b, x = res[ENCS[0]]
    ok = a >= 0.75 and x >= 2
    L += ["", f"Rule (EXPERIMENTS.md E184, fixed before): appearance matching is worth adding to the registry if, with the primary encoder, "
          f"AUROC ≥ 0.75 ({a:.2f}) and at the threshold keeping 95 % of right links it blocks ≥ 2 wrong links the storage rule keeps "
          f"({x}): {'met' if ok else 'not met'}."]
    Path("results/understanding/e184_anchor_embedding.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
