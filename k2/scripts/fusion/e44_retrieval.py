"""E44: multimodal retrieval of K1 steps — each 1 fps frame against K1's step phrases (k2/EXPERIMENTS.md E44).

Arms: (a) zero-shot (text tower), (b) prototypes (class centroid of the other dev videos' frames),
(c) mean of (a) and (b) logits; `other` logit b fitted leave-one-video-out. Writes per-second
posteriors over FU9's LABELS to data/e44_post/{enc}_{arm}/{v}.npz for `fu9_soft.py {enc} post:...`,
and results/fusion/e44_retrieval_{enc}.md (per-second accuracy). No API; CPU.
Usage: uv run python scripts/fusion/e44_retrieval.py siglip2_so400m|clip_l14
"""
import ast
import json
import re
import sys
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans

ENC = sys.argv[1]
sys.argv = [sys.argv[0], ENC, "post"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
import fu9_soft as F9  # noqa: E402  (per-second gold, FU9's LABELS)
from k2_bench.models import load_model  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
# FU2's node -> class table, read from its source (importing fu2_matching would run it)
NODE_CLASS = ast.literal_eval(re.search(r"NODE_CLASS = (\{.*?\n\})", open("scripts/fusion/fu2_matching.py").read(), re.S).group(1))
TEXT = ENC in ("clip_l14", "siglip2_so400m", "qwen3vl_emb2b")  # encoders with a text tower; others: prototype arms only (E44c)
SCALE = {"clip_l14": 100.0, "siglip2_so400m": 10.0}.get(ENC, 10.0)  # fixed logit scales (E44c: SigLIP's)
B_Q = np.arange(0.0, 1.001, 0.05)  # `other` logit candidates: quantiles of the per-second best class logit

graph = json.load(open("../k1/data/k1/graph.final.json"))
phr, cls = [], []
for n in graph["nodes"]:
    c = F9.MERGE.get(NODE_CLASS[n["canonical_action"]], NODE_CLASS[n["canonical_action"]])
    if c not in STEPS:
        continue
    for p in [n["action_phrase"]] + list(n.get("variant_phrases") or []):
        phr.append(f"a photo of someone {p.replace('heat_source', 'heat source').rstrip('.')}.")
        cls.append(c)
QUERY = "Retrieve the video frame that shows this cooking step."  # E44c (2): text-side instruction, fixed before
if ENC == "qwen3vl_emb2b":
    sys.path.insert(0, "scripts")
    from e44c_qwen3vl_embed import load  # noqa: E402
    T = load().encode(phr, prompt=QUERY, convert_to_numpy=True).astype(np.float32)
elif TEXT:
    T = load_model(ENC, "cpu").embed_text(phr)
if TEXT:
    T /= np.linalg.norm(T, axis=1, keepdims=True)
gold = {v: np.array([LABELS.index(r["gold"] if r["gold"] in STEPS else "other") for r in F9.data[v][0]]) for v in DEV}
X = {v: F9.data[v][1] for v in DEV}


def text_logits(v):
    S = X[v] @ T.T
    return np.stack([S[:, [j for j, c in enumerate(cls) if c == s]].max(1) for s in STEPS], 1) * SCALE


def proto_logits(v):
    C = []
    for k in range(len(STEPS)):
        F = np.concatenate([X[u][gold[u] == k] for u in DEV if u != v])
        c = F.mean(0)
        C.append(c / np.linalg.norm(c))
    return (X[v] @ np.stack(C).T) * SCALE


def other_logit(v):
    """E44b: `other` = max cosine to 8 k-means prototypes of the training videos' `other` seconds."""
    F = np.concatenate([X[u][gold[u] == len(STEPS)] for u in DEV if u != v])
    C = KMeans(8, random_state=0, n_init=4).fit(F).cluster_centers_
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    return (X[v] @ C.T).max(1) * SCALE


def softmax(Z):
    Z = Z - Z.max(1, keepdims=True)
    P = np.exp(Z)
    return P / P.sum(1, keepdims=True)


def post(Z, b):
    Z = np.concatenate([Z, np.full((len(Z), 1), b)], 1)
    Z = Z - Z.max(1, keepdims=True)
    P = np.exp(Z)
    return P / P.sum(1, keepdims=True)


def bal(pr, g):
    """Balanced accuracy over the classes present (FU9's heads are class-balanced; plain accuracy
    picks `other` everywhere, 70 % of seconds: the first run, recorded in EXPERIMENTS.md E44)."""
    return float(np.mean([(pr[g == k] == k).mean() for k in np.unique(g)]))


def main():
    raw = {"b": {v: proto_logits(v) for v in DEV}}
    if TEXT:
        raw["a"] = {v: text_logits(v) for v in DEV}
        raw["c"] = {v: (raw["a"][v] + raw["b"][v]) / 2 for v in DEV}
    L = [f"# E44 — K1 steps retrieved from the frame ({ENC})", "",
         f"{len(phr)} K1 phrases over {len(STEPS)} classes; `other` logit fitted leave-one-video-out.", "",
         "| Arm | per-second right (all) | balanced | K1-step seconds right | top-1 of the 7 on K1-step seconds (no `other`; chance 14 %) | `other` logit (median) |",
         "|---|---|---|---|---|---|"]
    for arm in [a for a in "abc" if a in raw]:
        d = Path(f"data/e44_post/{ENC}_{arm}")
        d.mkdir(parents=True, exist_ok=True)
        ok = n = kok = kn = k7 = 0
        bs, PR, G = [], [], []
        for v in DEV:
            tr = [u for u in DEV if u != v]
            grid = np.quantile(np.concatenate([raw[arm][u].max(1) for u in tr]), B_Q)  # scale-free
            acc = [bal(np.concatenate([post(raw[arm][u], b).argmax(1) for u in tr]),
                       np.concatenate([gold[u] for u in tr])) for b in grid]
            b = grid[int(np.argmax(acc))]
            bs.append(b)
            P = post(raw[arm][v], b)
            np.savez(d / f"{v}.npz", t=np.array([r["t"] for r in F9.data[v][0]]), P=P, classes=np.array(LABELS))
            pr = P.argmax(1)
            ok += (pr == gold[v]).sum()
            n += len(pr)
            m = gold[v] < len(STEPS)
            kok += (pr[m] == gold[v][m]).sum()
            k7 += (raw[arm][v][m].argmax(1) == gold[v][m]).sum()
            PR.append(pr)
            G.append(gold[v])
            kn += m.sum()
        L.append(f"| {arm} | {ok / n:.0%} | {bal(np.concatenate(PR), np.concatenate(G)):.0%} | {kok / kn:.0%} ({kn}) | "
                 f"{k7 / kn:.0%} | {np.median(bs):.2f} |")
    L += ["", "## E44b — `other` from 8 frame prototypes (no fitted constant)", "",
          "| Arm | per-second right (all) | balanced | K1-step seconds right | `other` seconds right |", "|---|---|---|---|---|"]
    oth = {v: other_logit(v) for v in DEV}
    for arm, base in [(a, b) for a, b in (("a2", "a"), ("b2", "b")) if b in raw]:
        d = Path(f"data/e44_post/{ENC}_{arm}")
        d.mkdir(parents=True, exist_ok=True)
        PR, G = [], []
        for v in DEV:
            P = softmax(np.concatenate([raw[base][v], oth[v][:, None]], 1))
            np.savez(d / f"{v}.npz", t=np.array([r["t"] for r in F9.data[v][0]]), P=P, classes=np.array(LABELS))
            PR.append(P.argmax(1))
            G.append(gold[v])
        pr, g = np.concatenate(PR), np.concatenate(G)
        m = g < len(STEPS)
        L.append(f"| {arm} | {(pr == g).mean():.0%} | {bal(pr, g):.0%} | {(pr[m] == g[m]).mean():.0%} | "
                 f"{(pr[~m] == g[~m]).mean():.0%} |")
    Path(f"results/fusion/e44_retrieval_{ENC}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
